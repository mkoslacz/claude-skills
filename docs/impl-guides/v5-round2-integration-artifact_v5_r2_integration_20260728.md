# Integration receipt — v5 remediation, round 2

- **Artifact:** `artifact_v5_r2_integration_20260728`
- **Run:** `run_v5_r2_integration_20260728` (`run_type: integration`)
- **Operation:** `cherry_pick`
- **Guide:** `artifact_v5_plan_20260728`
- **Toolkit version:** 1.23.0

## Heads

| | Ref set |
|---|---|
| `expected_head_set` (graph `current_refs`) | `sha256:43a80ea5e91883070471214c04ea51149615bc3b0fa8c8c379ae976a0bb62c58` |
| `result_ref_set` (verified snapshot at the round commit) | `sha256:815b4afe30c572ee8ca897ac5819007c7d38afe8e08cccf3b0e9448ccce26168` |

Round-2 merge commit `38ea3c9212159dd06c71532b5b8c6ab69302334a`, on `main`.
Snapshot `.review-lineage/pending/v5-round2.snapshot.json`, `verify-snapshot` →
`complete`. Same exclusion union as round 1.

## Attempt bound

One attempt: `attempt_v5_i_function_length`, card IMPL-7, case
`case_a3cdecf0dc328dfdf46bfea2`. It opened at `sha256:43a80ea5…` — the head
round 1's integration produced — which is why it could not have been opened
before that integration landed.

`case_ids` on this event is the exact union of the attached attempts' scopes:
one case. With round 1's fifteen, all sixteen of the guide's cases now carry an
integrated attempt.

## What the round did

All four functions the finding named are accounted for, none left silent —
which is the point of the card, since the previous round's DoD bound only the
file-size half of a finding that named file size *and* function length.

| Function | Before | After | Outcome |
|---|---|---|---|
| `ingress.ingest_review` | 223 | **144** | split at the preflight/construction seam |
| `projection_handlers._apply_artifact` | 160 | **83** | one helper per artifact type |
| `projection_handlers._apply_verification` | 156 | **84** | three seams |
| `cli.parser` | 191 | **209** | **stays whole**, justified in its own docstring |

Functions ≥150 lines in `lineage/`: **4 → 1**, and that one is the justified
`cli.parser`. It grew because recording the decision in a docstring costs lines
— the card asked for the docstring, and the DoD binds `parser` to "under the
threshold **or** a written justification", not to a number.

`ingest_review` had grown 217 → 220 → **223** across three rounds nominally
about it. That is the defect the card describes, and it was still happening
during this very remediation: round 1's IMPL-1 restructured the function and it
came out three lines longer than the audit had measured.

Two constraints held: the single atomic write stays inside `ingest_review`, so
the ingress is still one transaction; and the bare `validate_document_ref`
inside `_apply_artifact` stays bare on the projection path, because IMPL-2
deliberately bound the locator at write time only.

## Purity proof

The card required a byte-identical CLI diff. Run against the repository's own
`.review-lineage/` from a `git archive` of the base tree versus the refactored
tree, read-only:

| Command | Size | Result |
|---|---|---|
| `lint` | 296 B | identical |
| `project-cases` (all 64 cases) | 137,201 B | identical |
| `project-cases` (per id) | 146,651 B | identical |
| `resolve` × 4 pending requests | 223–231 B | identical |

None of those three commands reaches `ingest_review`, so that gap was closed
separately: a pinned-clock fixture ledger (8,643 B, deterministic across two
runs) covering genesis-with-bootstrap-marker, stale frontier, exact re-review,
the `CODE_HEAD_CARRIED_BY_OBSERVATION` movement path and eight refusal paths —
byte-identical. A further probe compared returned **key order**, which a sorted
dump cannot see, across seven paths including the twelve-key success return:
identical.

Layering: `git diff` contains zero changed import lines, so the dependency graph
is provably unchanged. No new file was created and no test was edited.

## Gates at the result ref

- `python3 -m unittest discover -s tests -t .` → **398 tests, OK**
- `python3 -m ruff check .` → clean · `python3 -m mypy` → clean, 13 source files
- `coverage report` → **76.5%**, exit 0 against `fail_under=73`
- `./install.sh` → exit 0, 17 skills linked
- `python3 references/lineage-v4.py lint --root .` → `complete`

## Boundary

**Unverified.** No `/impl-verify` has run and no case outcome changed — all
sixteen cases remain `open`. Merged to local `main` only: not pushed, not
deployed, not live.
