# Integration receipt — pipeline guide, Round 3

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `artifact_pipeline_plan_20260727` @ `sha256:d284f9ad6d06f02e3ffb195f127cdeb3e9e63d5c24dcb16719bcd31bc7bd7d38`
- **Integration run:** `run_r3_integration_20260727`
- **Operation:** `cherry_pick`
- **Date:** 2026-07-27
- **Toolkit version:** 1.17.0

## Heads

- **Expected head set:** `repo_claude_skills`/`toolkit` @ `sha256:5054dcbb92af28fe337e2d65ac1c1755e0705e2a16fa9d6a779ae1fbeb5df9ad`
- **Result ref set:** `repo_claude_skills`/`toolkit` @ `sha256:dc80d9d7812f0ce7235ad85164a2256d5b2e1dd71bd0edced5fe7e9f36007f84`

Snapshot scope: `DEFAULT_EXCLUSIONS` plus `docs/audits` and `docs/impl-guides`.
`verify-snapshot` → `complete`.

**This snapshot follows every in-scope write of the run** — `CLAUDE.md`,
`version.txt` and `CHANGELOG.md` are all inside the audited tree and all landed
in round commit `074c764`, before it was taken. That ordering is IMPL-12's own
rule, implemented in this round and followed by the run that implemented it.

## Attached attempts

| Attempt | Cases | Result ref set | Latest progress evidence digest |
|---|---|---|---|
| `att_r3_snapshothygiene_20260727` | `case_0534c4affce87fd8ffb6f2fe`, `case_05d25a2a7ef6dc63ed06e08f` | `sha256:dc80d9d7…` | see event `evt_att_r3_snapshothygiene_20260727_implemented` |
| `att_r3_mergepreconditions_20260727` | `case_13f27e7c06ff5aee3f1ca7e6`, `case_c9a9f4d5cf52c63a3196ba75` | `sha256:dc80d9d7…` | see event `evt_att_r3_mergepreconditions_20260727_implemented` |
| `att_r3_staleinstructions_20260727` | `case_cabf3a4071215114f860ae4d`, `case_cc867b945c6465294ec650ba`, `case_8638b5049b00dd7932af88ef`, `case_2d22be039935b0ce82e73541`, `case_bf6e6fb6ea6622c19039336c` | `sha256:dc80d9d7…` | see event `evt_att_r3_staleinstructions_20260727_implemented` |
| `att_r3_deferral_contractrow_20260727` | `case_6c9bf88a7070d0c09810cc66` | `sha256:dc80d9d7…` | see event `evt_att_r3_deferral_contractrow_20260727_implemented` |

All four are `work_state: implemented`, `evidence_state: unverified`. The exact
digests are in the events named above; they are not restated here, because a
value copied into prose is a second source of truth for something the ledger
already holds.

## Case scope

`case_ids` is the exact union of the four attached attempts' case scopes —
**ten cases**, computed from the graph before this receipt was written.

## The deferral attempt

`att_r3_deferral_contractrow_20260727` is the round's deferral attempt, and it
exists for precisely the reason IMPL-11 documents rather than as a formality.

Workstream H applied a sentence Workstream C recorded in Round 1, routing an
implementation report's findings to a `## Findings` table. That made
`references/lineage-v4.md`'s source-kind row — which said an
`implementation_report` opens cases from "its known-limitations / deferred
table" — name a section that no longer exists. The leftover belongs to
`case_6c9bf88a7070d0c09810cc66` (IMPL-3, *define what carrying a finding forward
means*), whose attempt `att_r3_contractvocab_20260727` was already `implemented`
and integrated in Round 1. `allowed_transitions["implemented"]` is the empty set,
so nothing could be recorded against it.

Rounds 1 and 2 each produced cross-file leftovers too, and neither needed a
deferral attempt: both were found at merge time and applied before the raising
attempt's progress event. That is the difference the card now states — the
deadline is `implemented`, not integration, and it is the ordering that decides
which instrument applies.

Its hypothesis was authored here rather than read from the guide, because the
guide planned no such attempt. It uses the contract's digest inputs —
`sha256({"hypothesis": …})`, no `canonical_json` wrapper and no `case_ids` —
which is the convention this release defines. The guide's own eight attempt
groups keep their published digests, since one guide's attempts must stay
comparable to each other.

## What moved the code

| Tag | Agent commit | Landed as | Cards |
|---|---|---|---|
| `impl-save/F` | `b9692643567d8ac4fb37f99630b46edbef9b42a5` | `f47dd02` | IMPL-12, IMPL-13, IMPL-14, IMPL-15 |
| `impl-save/H` | `d24a14db48fe530f4fef5d2215d0a856982d2ef5` | `a250797` | IMPL-16, IMPL-18, IMPL-19, IMPL-20, IMPL-22 |

Workstream H ran sequentially on top of F+G because all nine cards edit one
file. An earlier single agent covering all nine died to an API stall having
committed nothing; its worktree was clean at the correct base, so nothing was
recoverable and nothing was lost. The relaunch split along the attempt
boundaries that already existed.

## Verification evidence

`python3 -m unittest discover -s tests -t .` → **315 tests, OK**. Round 2 left
272; F+G added 29 and H added 43, and the totals reconcile exactly. `./install.sh`
succeeds and all 16 skills still resolve `references` as a symlink. No
pre-existing test was deleted or skipped.

Both Round 3 agents mutation-checked their own new pins — 23 sites / 23 failures
and 27 sites / 27 failures. The first sweep found a **vacuous test of its own**:
an unscoped `assertIn` that stayed green after the real instruction was deleted,
because the same sentence also appears in the file as a cross-reference. It was
rescoped positionally, and the second agent adopted the same technique and
found two more vacuous assertions before its sweep.

## Boundary

This receipt records that code moved between two heads and that four attempts
are `implemented`. It is **not** verification: all ten cases remain `open`, no
`verification_recorded` event exists for any of them, and `start-impl` may never
emit one. Nothing here is merged to a remote, deployed, or live-verified.
