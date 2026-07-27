# Integration receipt — pipeline guide, Round 2

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `artifact_pipeline_plan_20260727` @ `sha256:d284f9ad6d06f02e3ffb195f127cdeb3e9e63d5c24dcb16719bcd31bc7bd7d38`
- **Integration run:** `run_r2_integration_20260727`
- **Operation:** `cherry_pick`
- **Date:** 2026-07-27
- **Toolkit version:** 1.16.0

## Heads

- **Expected head set:** `repo_claude_skills`/`toolkit` @ `sha256:72e03cdf4a66d4a51e7814213124b45b74e38a2a25d054dedaeb44bcc130b4f6`
- **Result ref set:** `repo_claude_skills`/`toolkit` @ `sha256:5054dcbb92af28fe337e2d65ac1c1755e0705e2a16fa9d6a779ae1fbeb5df9ad`

Snapshot scope: `DEFAULT_EXCLUSIONS` plus `docs/audits` and `docs/impl-guides`.
`verify-snapshot` → `complete` before this receipt was written.

## Attached attempts

| Attempt | Cases | Result ref set | Latest progress evidence digest |
|---|---|---|---|
| `att_r3_attemptunit_20260727` | `case_bcf32984fab665876684660f`, `case_e4f26f80d681a7f1987a0c82`, `case_31fe8a442e724b32ef624fbb`, `case_04bff217d3ef50c9589d31c9` | `sha256:5054dcbb…` | `sha256:9ea48b891f4de07419d22492cabc94d8c3faea8b970df455512a1a5753b53529` |
| `att_r3_guidehygiene_20260727` | `case_43fa5aa63968f1b0fad34b0a`, `case_cb2723e4bc74890dd1cce968`, `case_03176fdcbc4bd2ca24179d28`, `case_5b52732d4fcdd34c0d8514a9` | `sha256:5054dcbb…` | `sha256:88a8204f2b63c3e6f21ec45ffa7c03775b6b6b7073008c0d241b96581ecdb4fe` |

Both are `work_state: implemented`, `evidence_state: unverified`.

## Case scope

`case_ids` is the exact union of the two attached attempts' case scopes —
**eight cases**, computed from the graph before this receipt was written.

1. `case_03176fdcbc4bd2ca24179d28` — IMPL-5
2. `case_04bff217d3ef50c9589d31c9` — IMPL-21
3. `case_31fe8a442e724b32ef624fbb` — IMPL-11
4. `case_43fa5aa63968f1b0fad34b0a` — IMPL-2
5. `case_5b52732d4fcdd34c0d8514a9` — IMPL-7
6. `case_bcf32984fab665876684660f` — IMPL-9
7. `case_cb2723e4bc74890dd1cce968` — IMPL-4
8. `case_e4f26f80d681a7f1987a0c82` — IMPL-10

## The IMPL-10 ownership decision

The guide requires a decision before Round 2 launches, because IMPL-10 spans
Workstream D's attempt and Workstream E's file. **The case stayed in attempt
`att_r3_attemptunit_20260727`** — D's own hypothesis says the definition must be
stated "in both skills" — while the edit was made by the Workstream E agent, the
exclusive owner of `impl-guide/SKILL.md`. Attempt scope and file ownership are
orthogonal; only the second is a concurrency constraint.

Neither agent needed the other's output. Round 1 had already pinned the attempt
unit and the digest inputs in `references/lineage-v4.md`, so both consumed the
contract instead of each other. The merged result was checked: `impl-guide`'s
card format carries no hypothesis, its attempt-group header carries both digests,
and both skills spell the digest input the same way the contract does.

## What moved the code

| Tag | Agent commit | Landed as | Cards |
|---|---|---|---|
| `impl-save/D` | `48da00aff1b6aa07fa0c3238cc73027337810e82` | `7726169` | IMPL-9, IMPL-11, IMPL-21 |
| `impl-save/E` | `84d20775ac600b981cbb17c24ef6605f9e6f3ea3` | `a8ebe48` | IMPL-2, IMPL-4, IMPL-5, IMPL-7, IMPL-10 |

Round commit `c6e4979` additionally carries two cross-file items found at merge
time and applied **before** either attempt's progress event — the ordering
IMPL-11 documents as the path that needs no deferral attempt:

- `start-impl/SKILL.md`: the guide supplies the hypothesis, and how to treat a
  guide whose published digests use a superseded convention.
- `references/goal-loop.md`: the third occurrence of IMPL-4's filename
  composition defect, in a file no workstream owns.

## Verification evidence

`python3 -m unittest discover -s tests -t .` → **243 tests, OK**. Round 1 left
197; Workstreams D and E added 19 and 27, and the totals reconcile exactly. No
pre-existing test was deleted or skipped. Both agents additionally mutated their
own load-bearing assertions and confirmed each one fails when its subject is
broken — worth recording because exact-string tests pass on first write and can
otherwise pin nothing.

## Boundary

This receipt records that code moved between two heads and that two attempts are
`implemented`. It is **not** verification: all eight cases remain `open`, no
`verification_recorded` event exists for any of them, and `start-impl` may never
emit one. Nothing here is merged to a remote, deployed, or live-verified.
