# Integration receipt — verify-round-debt, round 1

- **Guide:** `art_v5p_findings_plan_20260729` at `sha256:2165e01c411d71576cb7ef4ed97a21f2b23c8ea49961813cdd30d25b6c1e56ed`, producing run `run_v5p_findings_plan_20260729_r2`
- **Run:** `run_v5pf_integration_20260729` (`integration`)
- **Artifact:** `artifact_v5pf_integration_20260729` (`integration_receipt`)
- **Operation:** `cherry_pick`
- **Expected head:** `sha256:c79ce43e1c3ca2ca9e38b1b795f5fad18cda7463889408030489a6dad2925eef`
- **Result head:** `sha256:92f516743a6cc02022c85efc7bd078db27d87fc2ba4fe0a3b8e7b951ba989aa8`
- **Manifest:** `.review-lineage/pending/run_v5pf_integration_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Round commit:** `292901de3b91f502b9bc531774f2a997d626504a`

## Case scope — computed before this receipt was written

`case_ids` is the exact union of the three attached attempts' scopes: **4 cases**,
matching the guide's full scope, so `outstanding_case_ids` is empty for this guide.

| Attempt | Cards | Cases | Workstream commit |
|---|---|---|---|
| `attempt_v5pf_a_report_mechanics` | IMPL-1, IMPL-2 | `case_2b2500b718c6d3c90f70ab52`, `case_c25f6650f2b5f0a740705e2a` | `96f14257fea17820aaa17c9cfb775f829b56bb1f` |
| `attempt_v5pf_b_ledger_clock` | IMPL-3 | `case_7c7c1489131de208f998f70c` | `fbba72e0ecd557b3766566b2005c8fa2f97be193` |
| `attempt_v5pf_c_release_tag` | IMPL-4 | `case_37e0b5cce794ca5901964b22` | `07a084caddf8c97184fc933a134c2582ac3b6d4c` |

Union, sorted: `case_2b2500b718c6d3c90f70ab52`, `case_37e0b5cce794ca5901964b22`,
`case_7c7c1489131de208f998f70c`, `case_c25f6650f2b5f0a740705e2a`.

## What was integrated

Three cherry-picks onto `main`, in order A → B → C, each verified against the
declared base `28088ccf51178b791b43e5688352d51b49ea78dc` with
`git merge-base --is-ancestor` before the pick. No conflicts; no file was touched
by two workstreams.

One cross-file sentence was applied at the merge, not by an agent: workstream B's
writer-clock paragraph in `references/lineage-v4.md` `## Event envelope`, a file B
does not own. It was applied **before** B's `attempt_progressed`, so no deferral
attempt was needed.

No `Ownership collision:` was reported by any workstream.

## Verification evidence at this head

| Gate | Result |
|---|---|
| `python3 -m unittest discover -s tests -t .` | 627 passed, 1 pre-existing skip (baseline 590, +37) |
| `python3 -m ruff check .` | All checks passed |
| `python3 -m mypy` | Success: no issues found in 13 source files |
| branch coverage, `fail_under = 73` | TOTAL **77.6%** (baseline 77.5%) |
| `./install.sh` | 17 skills, 34 links across 2 agents |
| `python3 references/lineage-v4.py lint --root .` | `complete`, no errors, no warnings |

## Orchestrator-owned DoD items run in the main checkout

- **IMPL-4, `(orchestrator-only)`** — annotated `v1.24.0` created on
  `17eb61a233e85b5f8ab60589eb1b28295bf86513`. `git cat-file -t v1.24.0` → `tag`;
  that commit's `version.txt` → `1.24.0`;
  `git tag --list 'v*' --sort=-version:refname | head -1` → `v1.24.0`.
- **IMPL-3, `(orchestrator-only)`, marked at launch** — no committed ledger byte
  changed: `git diff HEAD -- .review-lineage/` empty at the merge; 400 event files
  present before this round's own integration events.
- **IMPL-3, `(orchestrator-confirms)`, marked at launch** — `lint --root .`
  `complete` on the real ledger.

## Boundary

This receipt records that code moved from one head to another and that the gates
above passed at the result head. It is **not** verification: every case in scope
remains `open`, every attempt remains `unverified`, nothing is merged to a remote
and nothing is deployed. Only `/impl-verify` may close a case.
