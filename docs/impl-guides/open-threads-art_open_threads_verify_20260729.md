# Implementation Verification Report

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`.
- **Guide:** `art_open_threads_plan_20260729` at `sha256:dd5db5f580bc713046cb07c5b8fbddedd47d07b9f39c01252150f94affcbb6ef`; run `run_open_threads_plan_20260729`.
- **Implementation report read:** `art_open_threads_impl_20260729` at `sha256:3a5af8249345af5312fa8417c549e6fa43a8637255ea13c05fd6d328e7d242fd`; run `run_open_threads_impl_20260729`.
- **Verification run / artifact:** `run_open_threads_verify_20260729` / `art_open_threads_verify_20260729`.
- **Verified ref set:** `repo_claude_skills` / `toolkit` → `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`.
- **Graph frontier before this verify:** `evt_9f8917260dcc62addbbacceb`.
- **Authority:** only this verification may mark the guide's capability cases `verified_delivered`; it does not merge, push, deploy, or close any defect.

## Verification verdict

**Partial.** IMPL-1 through IMPL-5 satisfy their definitions of done. IMPL-6
requires that no active hand-maintained skill count survive unguarded across the
repository. `AGENTS.md:5` and `AGENTS.md:92` still say 17 although the
filesystem contains 18 skills. This is a persistent existing finding
(`case_4cd8f5bfc43d7a6ab9728fb7`), not a reason to alter the frozen guide or
implementation report; IMPL-6 remains open.

## Verification moment

- **Date:** 2026-07-29 22:52:45 CEST.
- **Branch / commit:** `codex/impl-guides-20260729` / `3326915266fc878793a816c490b9785ed16af234`.
- **Toolkit version:** 1.30.0.
- **Snapshot:** fresh canonical snapshot at the verified ref; all quality caches were redirected to `/private/tmp`.
- **Symlink boundary:** `tests.test_shared_reference_integrity` ran only in this primary worktree, never in a worktree.

## Quality gates

| Gate | Result |
|---|---|
| Primary-tree shared-reference integrity | 5 passed |
| Open-threads focused contracts | 263 passed |
| `python3 -m unittest discover -s tests -t .` | 759 passed |
| `python3 -m ruff check . --cache-dir /private/tmp/claude-skills-ruff-cache-open-threads` | clean |
| `python3 -m mypy --cache-dir /private/tmp/claude-skills-mypy-cache-open-threads` | 17 source files, clean |
| Coverage with external `COVERAGE_FILE` | 78.3%, above `fail_under=73` |
| Current `lint` projection | complete; 4 named unreadable artifacts and 7 historical unadmitted rows |

## Per-card verification

### IMPL-1 — The `open-threads` skill and its sweep document — pass

`open-threads/SKILL.md` has valid skill frontmatter, Polish and English triggers,
and is 26,246 bytes: inside the 10,000–35,000 procedural band and below the
cap. Its internal `references` link resolves to `../references` in the primary
checkout. The procedure defines a dated, re-derived sweep that is explicitly
not a graph artifact, and carries the five required refusals: it closes nothing,
edits no registered artifact, paraphrases no source row, resolves authority from
graph identity rather than a filename, and never guesses a producer. The
repository integrity test derives the inventory from disk rather than naming
this new skill.

The installation script was re-read and syntax-checked. Its generic
`*/SKILL.md` traversal includes this skill and validates every internal
`references` symlink before linking either client; no client home-directory
state was changed during verification.

### IMPL-2 — Admission performed by the skill, with the producer reproduced — pass

The four-rung producer ladder, oldest-first one-artifact admission loop, current
CAS head, `--artifact-file` route, expiry boundary, and final halt are present
both in the skill and the shared lineage contract. The recorded reproduction was
re-run: parsing `pipeline-review-20260727.md` with candidate
`extended-code-review` returns
`sha256:1b7245d3e5722623ca9f1fe1d18493c4b22b67e450e2159f55c218ab6b72160a`,
which equals the registered `artifact_pipeline_review_20260727` receipt.

### IMPL-3 — Live threads separated from fixed ones by measurement — pass

The procedure makes triage mandatory after admission and before routing, fixes
the four states (`live`, `absent`, `foreign`, `unmeasurable`), requires
current-head measurement beside every classification, and explicitly refuses
age- or wording-only decisions. The `absent` route remains a source-artifact
guard card rather than silently discarding an open case.

### IMPL-4 — A finding's repository named, and the route to a case there — pass

The `foreign` route is location-resolution based, names both roots, requires a
literal carry brief, and permits a target case only through a scoped target
review that independently re-verifies the row. It correctly limits a proposed
observing-root `deferred` outcome to explicit operator confirmation and states
that it is not closure.

### IMPL-5 — `lint` names unreadable finding artifacts — pass

The current complete lint result exposes exactly four IDs through
`unreadable_findings_artifacts`:
`art_code_review_v4_20260727`, `art_code_review_v5_20260728`,
`artifact_code_review_20260727_v3`, and
`artifact_root_code_review_20260727`. Focused findings-ingress tests passed,
including the return-path and mutation guards.

### IMPL-6 — The skill count becomes derivable, and the new skill is documented — partial

The derived tests, README table/pipeline, and CLAUDE key-module entry are present
and green. The repository-wide active-surface scan still finds two stale,
unguarded counts in `AGENTS.md`. Historical text in docs, references, and test
fixtures is distinct from this current project entrypoint. Because the DoD says
no active hand-maintained count may survive unguarded, the card cannot be
marked complete merely because the guide's original ownership map omitted that
file.

## Case outcomes

| Case | Result recorded by this verify | Outcome after recording |
|---|---|---|
| `case_49b1e892a5590b7057f32fd7` | resolved | `verified_delivered` |
| `case_66f363d3b6cd91f12a2b70bf` | resolved | `verified_delivered` |
| `case_1ca9c81135ca27b885234ac4` | resolved | `verified_delivered` |
| `case_1287d70667cddcffeb4ddd9b` | resolved | `verified_delivered` |
| `case_5bdb1270c92bc831df74fea7` | resolved | `verified_delivered` |
| `case_efa45f7cb354ebb03dd332cb` | unresolved | open; failed evidence |

## Holistic audit

No sealed guide or implementation report was changed. No client installation,
deployment, upstream push, or live-system action was performed. The only
retained gap is already a graph finding, so this report deliberately creates no
duplicate findings row or replacement plan.

## Findings

No new findings. IMPL-6 reproduces existing open defect
`case_4cd8f5bfc43d7a6ab9728fb7`: the current Codex entrypoint still carries
the two stale counts. It remains evidence for future routing, not an in-verify
plan.

