# Integration receipt — v5 remediation, round 1

- **Artifact:** `artifact_v5_r1_integration_20260728`
- **Run:** `run_v5_r1_integration_20260728` (`run_type: integration`)
- **Operation:** `cherry_pick`
- **Guide:** `artifact_v5_plan_20260728`
- **Toolkit version:** 1.22.0

## Heads

| | Ref set |
|---|---|
| `expected_head_set` (graph `current_refs`) | `sha256:6f1a2a206d1390cb7838995517f1334837268da701dc3b68b071f6f0b41713b2` |
| `result_ref_set` (verified snapshot at the round commit) | `sha256:43a80ea5e91883070471214c04ea51149615bc3b0fa8c8c379ae976a0bb62c58` |

Round-1 merge commit `30e962dfede5943df3c8eef5d365131c1c818cb9`, on `main`.
Snapshot `.review-lineage/pending/v5-round1.snapshot.json`, `verify-snapshot` →
`complete`. Exclusions: `DEFAULT_EXCLUSIONS` unioned with this run's
`docs/audits` and `docs/impl-guides`.

## Attempts bound

Eight attempts, each opened at `sha256:6f1a2a20…` and each recording
`work_state: implemented`, `evidence_state: unverified` at
`sha256:43a80ea5…`:

| Attempt | Cards | Cases |
|---|---|---|
| `attempt_v5_a_write_path` | IMPL-1, 2, 3, 5 | 4 |
| `attempt_v5_b_exclusions` | IMPL-4 | 1 |
| `attempt_v5_c_reference_guards` | IMPL-6, 12 | 2 |
| `attempt_v5_d_byte_budgets` | IMPL-8, 10 | 2 |
| `attempt_v5_e_coverage_gate` | IMPL-9 | 1 |
| `attempt_v5_f_merge_match` | IMPL-11 | 1 |
| `attempt_v5_g_enumerations` | IMPL-13, 14, 15 | 3 |
| `attempt_v5_h_dump_artifact` | IMPL-16 | 1 |

`case_ids` on this event is the exact union of those eight scopes — **15 cases**.
The guide's sixteenth case, `case_a3cdecf0dc328dfdf46bfea2` (IMPL-7, function
length), is round 2 and is deliberately outside this integration.

## Cross-file work applied at merge

Exclusive file ownership meant three workstreams needed text in files they did
not own. All of it was applied **before** the raising attempt's
`attempt_progressed`, so it is recorded against that attempt and no deferral
attempt was opened:

- **A → `references/lineage-v4.md`** — the three-event bootstrap batch and
  `recover-init`'s two possible journal shapes; locator binding at
  `register-artifact`; the dedicated-writer table's `artifact_registered` row.
- **D → `CLAUDE.md`** — `skill-byte-budget.md` in the Project Structure block,
  both shared-reference lists (11 → 12), and the Writing Skills budget rule.
- **E → `CLAUDE.md`** — diff coverage named in the quality-gate line.
- **Orchestrator → `CLAUDE.md`** — `case_373ae0f84de280040b83386e` marked
  `verified_resolved`; it was cited as a live contrast and is closed.

`CLAUDE.md` exceeded its 40,000-byte cap at 40,350 after those edits and was
returned to **39,958** by spilling the silent-symlink gotcha to
`docs/pipeline-notes.md` — using the spill-by-default route IMPL-10 introduced
in the same round, over the mechanism IMPL-6/IMPL-12 had just made
mechanically guarded.

## Gates at the result ref

- `python3 -m unittest discover -s tests -t .` → **398 tests, OK** (baseline 354, +44)
- `python3 -m ruff check .` → clean
- `python3 -m mypy` → clean, 13 source files
- `python3 -m coverage run -m unittest discover -s tests -t . && python3 -m coverage report`
  → **76.3%**, exit 0 against the `fail_under=73` this round introduced (was 75.7%)
- `./install.sh` → exit 0, 17 skills linked, new inner-symlink pre-check passing
- `python3 references/lineage-v4.py lint --root .` → `complete`, no errors, no warnings
- 17/17 `{skill}/references` symlinks resolving in the main tree
- 15/15 new per-area reference files resolving through their skill's symlink

## Boundary

**Unverified.** No `/impl-verify` has run, and no case outcome changed. This
event records that work was integrated at an exact code head; it closes nothing.
Merged to local `main` only — not pushed, not deployed, not live.
