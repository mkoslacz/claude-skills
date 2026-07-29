# Integration receipt — prototype stakeholder loop, round 1

- **Guide:** `art_prototype_loop_plan_20260728` at `sha256:17d27d47c3b6378465e8a0edfb50936f68154cd06cd0fcd483e5c2494f084fa4`, producing `run_prototype_loop_planning_20260728`
- **Run:** `run_prototype_loop_round1_integration_20260729` (`integration`)
- **Artifact:** `art_prototype_loop_round1_integration_20260729` (`integration_receipt`)
- **Operation:** `cherry_pick`
- **Expected head:** `sha256:5ce24dace6b263766be8c348ab90ff4ce4b73fa8fc1076bcf826ffc3e89faff9`
- **Result head:** `sha256:5fa57cd7c95d55d0ddb1b8c3f2e758e4a4724b21984932dfd2254e777a58c930`
- **Manifest:** `/tmp/prototype-loop-round1-snapshot-20260729.json`, `verify-snapshot` → `complete`
- **Round commits:** `9256703`, `a89a0da`, `c8bea39`, `e048336`, `6ea98cb`, `bc1f901`
- **Release:** none in this round; IMPL-15 belongs to the dependent round 2.

## Case scope — computed before this receipt was written

The five attached capability attempts cover the exact union of all four guide
cases. They carry `approach_digest`; no event claims a root cause, verification,
deployment or closure.

| Attempt | Cards | Case | Workstream commits |
|---|---|---|---|
| `attempt_proto_a_comment_layer` | IMPL-1–2 | `case_d1906ee0a7f8e27c1a0eaadb` | `b57e90d` → `9256703` |
| `attempt_proto_b_dump_writeback` | IMPL-3–4 | `case_d1906ee0a7f8e27c1a0eaadb` | `db4438c`, `c3d2339` → `a89a0da`, `c8bea39` |
| `attempt_proto_c_generators` | IMPL-5–6 | `case_064fdb1c5143b09e75a4552e` | `9314504` → `e048336` |
| `attempt_proto_d_panel_sheets` | IMPL-7–8 | `case_be1f9051273bfbc33cb232ce` | `7cc3aac` → `6ea98cb` |
| `attempt_proto_e_self_refresh` | IMPL-9–10 | `case_3907d37f34ef2ca7352cecfd` | `1228ab9` → `bc1f901` |

## Orchestrator-owned evidence

- The comment layer is opt-in: Firebase CDN, five-method adapter, stable view
  anchors, re-anchoring/orphan tray, live pins, deep links, `?nopanel=1` and
  `file://` guards, example configuration and restrictive Firestore rules.
- The agent loop uses Firebase Admin only through a service-account path. Its
  dump frames reviewer prose as untrusted data, refuses `research/`, preserves
  full message history and deep links; apply detects stale threads and touches
  the parent thread document on every agent reply so subscribed pins refresh.
- Changelog and declared-use-case generators write atomic panel JSON and
  engineering documentation. The panel adds one lazy content-sheet primitive,
  reusing it for both generated payloads and retaining state in links.
- Refresh orchestrates changelog → use cases → optional preview hook → Figma;
  its workflow carries `paths-ignore`, `[skip ci]`, concurrency cancellation,
  full history, Node 22 and conditional write-back.
- **Result-tree checks:** 707 tests passed; ruff clean; mypy clean over 14
  source files; branch coverage 78.6% against `fail_under=73`; all seven new
  JavaScript files passed `node --check`; workflow YAML parsed; graph lint and
  five `start-impl` postflight resolutions returned `complete`.

## Boundary

The scaffold has no standard producer for hub `preview-*.png`. The refresh
command therefore accepts an explicit preview hook and reports a named skip
instead of inventing a second capture path. This is an implementation finding
for the final implementation report, not a new card or a claim of completion.

This receipt binds code movement and unverified implementation evidence only.
All four cases remain open until `/impl-verify` records `verified_delivered`.
