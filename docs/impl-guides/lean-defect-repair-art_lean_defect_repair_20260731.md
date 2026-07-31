# Implementation Report — Lean-root defect repair (IMPL-1, IMPL-2)

- **Guide:** `docs/impl-guides/lean-root-defects-art_lean_root_defects_20260731.md`
- **Date:** 2026-07-31
- **Toolkit version:** 4.0.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `art_lean_root_defects_20260731`; guide cases `case_9e12a41ba2267f5108723c20`, `case_2ac682b7662ff5255ffe70a0`, `case_70f57735fc7ab85112f5c53b`, `case_170425e9b3198680a10fbacd`; outstanding `case_70f57735fc7ab85112f5c53b`, `case_170425e9b3198680a10fbacd`
- **Graph frontier:** `evt_lean_progress_b_20260731` at the time this report's bytes were finalized
- **Attempts:** one entry per attempt, in the order they were opened:
  - **Attempt:** `attempt_lean_ingress_staging`; attempt cases `case_9e12a41ba2267f5108723c20`; hypothesis `hyp_4b838bbdec1e603e` (`sha256:4b838bbdec1e603e4acf015976af6c243293dd6cf18f41e007ff703803c86206`); root cause `sha256:3b5d45b16cef3bfa609b4e9984b38b40ad6505809ed56bca8d53e5cce0e74d18`
    **Base / expected / result refs:** base and expected `git:b135439435504a1935a71edcb1bb5c7fac4d5065`; result `git:44833baddeced425d4853ba3cd9d455807dc6020`
    **Work state:** implemented; **integration state:** merged
    **Route change:** none
  - **Attempt:** `attempt_lean_cli_status`; attempt cases `case_2ac682b7662ff5255ffe70a0`; hypothesis `hyp_811d1a6977e49c4a` (`sha256:811d1a6977e49c4ad2a1269919229a9f829705b8600bbb58aa050fa9738c3d59`); root cause `sha256:6bb75e9c3c7e0833d98bb96172996b578a58976baaee913207afb82b6bb06593`
    **Base / expected / result refs:** base and expected `git:b135439435504a1935a71edcb1bb5c7fac4d5065`; result `git:44833baddeced425d4853ba3cd9d455807dc6020`
    **Work state:** implemented; **integration state:** merged
    **Route change:** none
- **Integrations:** one entry per `integration_recorded` that bound an attempt:
  - **Integration:** `evt_lean_integration_20260731`; operation `merge`
    **Heads:** `git:b135439435504a1935a71edcb1bb5c7fac4d5065` → `git:44833baddeced425d4853ba3cd9d455807dc6020`
    **Attempts bound:** `attempt_lean_ingress_staging`, `attempt_lean_cli_status`; **cases:** `case_9e12a41ba2267f5108723c20`, `case_2ac682b7662ff5255ffe70a0` — the exact union of those attempts' scopes
    **Integration proof:** unavailable — the lean cutover removed the `integration_proof_*` fields from `_apply_integration` entirely; the report template still requires the triple, which is finding 3 below.
- **Movement records:** none
- **Evidence/release boundary:** unverified; merged into `main` but not deployed; never infer live state.

## Semantic retrieval
- **Semantic summary:** Two lean-root defects repaired in one round — the caller-written ingress staging directory is now git-ignored so the documented review-ingress recipe no longer refuses itself with `GIT_TREE_DIRTY`, and the CLI's `main()` maps `OSError` onto the `unavailable` status instead of escaping as a traceback with an undefined exit code; implemented and merged, verification not yet run.
- **Delivery state:** implemented — not verified, not deployed.
- **Source provenance:** guide `art_lean_root_defects_20260731` at `git:b135439435504a1935a71edcb1bb5c7fac4d5065`
- **Retrieval terms:** ingress staging gitignore, GIT_TREE_DIRTY self-refusal, CLI exit-status contract, HOST_IO_UNAVAILABLE reason code, attempt_dispatch deleted, lean root live cycle

## Summary

Both selected cards landed on the first attempt, with no route change from either
recorded hypothesis. The round was run as the verification cycle of the lineage
diet's Step 5, so its second product is a set of observations about the lean
pipeline itself, in `## Findings` below.

The headline: this round could not follow its own skill's documented route. The
review ingress refused itself because the recipe stages inside the tree the
admission requires to be clean (that was IMPL-1, now fixed), and `/start-impl`
names `start-impl/tools/attempt_dispatch.py` as the only route that may open an
`attempt_started` — a file the Step 2 cutover deleted. Both attempts were opened
through the generic `append` writer instead, which the graph permits because
`attempt_started` is an ordinary lifecycle event.

## Results

| Card | Case | State | Files changed (from the diff) |
|---|---|---|---|
| IMPL-1 | `case_9e12a41ba2267f5108723c20` | implemented | `.gitignore`, `tests/test_lineage_lean_invariants.py` |
| IMPL-2 | `case_2ac682b7662ff5255ffe70a0` | implemented | `lineage/cli.py`, `tests/test_lineage_v4_cli_flags.py` |

Commit `44833baddeced425d4853ba3cd9d455807dc6020`, 4 files, +179 lines.

Quality tier 2, detected once at the baseline and reused:

```
Quality tier: 2
  tests:    PYTHONPYCACHEPREFIX=/tmp/claude-skills-pycache python3 -m unittest discover -s tests -t .
  lint:     PYTHONPYCACHEPREFIX=/tmp/claude-skills-pycache python3 -m ruff check --cache-dir /tmp/claude-skills-ruff-cache .
  coverage: PYTHONPYCACHEPREFIX=/tmp/claude-skills-pycache COVERAGE_FILE=/tmp/claude-skills-coverage python3 -m coverage run --branch -m unittest discover -s tests -t .
  mutation: none
A gate marked `none` is absent by fact, not by omission.
```

Baseline before the round: 857 tests, OK. After: 863 tests, OK. `ruff format
--check`, `ruff check` and `mypy` all clean.

### DoD records

**IMPL-1 (record-required)** — a request staged where the recipe says, and what
git says about it:

```
$ git status --porcelain
 M .gitignore
 M tests/test_lineage_lean_invariants.py
?? .review-lineage/v4/events/...json      (5 in-flight graph events)
(no line mentions .review-lineage/pending)

$ git check-ignore -v .review-lineage/pending/art_probe.review-ingress.json
.gitignore:13:.review-lineage/pending/	.review-lineage/pending/art_probe.review-ingress.json
```

**IMPL-2 (record-required)** — the reproduction, after the fix:

```
$ python3 references/lineage-v4.py gc --root $T      # $T/.review-lineage/pending is mode 500
{
  "reasons": [
    "HOST_IO_UNAVAILABLE:PermissionError:request.json"
  ],
  "status": "unavailable",
  "warnings": []
}
exit=12
```

Before the fix the same command printed a `PermissionError` traceback on stderr,
nothing on stdout, and exited `1`.

## Architectural changes

None. `host_io_reason` is a private CLI helper, not a new shared mechanism.

## Warnings

`current_refs` now names `git:44833bad…` while the working tree carries later
documentation commits. That is the ordinary lean-root state described in finding
5, not a defect in this round.

## CLAUDE.md Changes Made

None in this round; the Step 5 record updates CLAUDE.md separately.

## Deviations from plan

- **Attempts were opened through `append`, not `start-impl/tools/attempt_dispatch.py`.**
  The tool does not exist (finding 1). The `evidence_digest_contract:
  attempt-progress/v1` marker the tool would have stamped was supplied in the
  event payload instead, and the graph accepted it.
- **The ingress request was staged outside the repository** (session scratchpad)
  rather than under `.review-lineage/pending/`, because at the time of the
  ingress the ignore rule this round added did not yet exist.

## Failed / skipped cards

IMPL-3 and IMPL-4 were not selected for this round; their cases
`case_70f57735fc7ab85112f5c53b` and `case_170425e9b3198680a10fbacd` remain open
and are carried as outstanding guide cases above. An implemented subset is not a
completed guide.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | defect | ❌ crit. | start-impl/SKILL.md | `start-impl/SKILL.md` names `start-impl/tools/attempt_dispatch.py` as the only continued-flow route that may open `attempt_started`, but the Step 2 lean cutover (commit b6d1903) deleted that file; only a stale `__pycache__/attempt_dispatch.cpython-312.pyc` remains. Following the kernel as written makes every continued `/start-impl` unrunnable. This round opened both attempts through the generic `append` writer instead, which the graph permits because `attempt_started` is an ordinary lifecycle event. | Either restore the dispatcher or rewrite the kernel's attempt-opening clause against `append`, and add an absence test asserting every `*.py` named in a `SKILL.md` exists on disk — the same shape as the existing artifact-name absence tests. |
| 2 | defect | ⚠️ med. | references/lineage-v4-artifacts.md | A guide artifact must carry its **source artifact's** ref set, not the checkout's — `_guide_cases_and_source_artifact_ids` raises `GUIDE_SOURCE_REF_MISMATCH` otherwise — and `ARTIFACT_RUN_REF_MISMATCH` then forces the planning run to the same set. Neither `impl-guide/SKILL.md` nor the artifacts companion states this. This run appended a planning run at the checkout's head, had the registration refused, and left one immutable useless `run_recorded` event (`run_lean_root_plan_20260731`) on the graph, since an event cannot be amended. | State in `### Artifact finalization order` that a produced artifact and its run carry the *source's* ref set, and name the two error codes. |
| 3 | defect | ⚠️ med. | references/start-impl-finalization.md:291 | The implementation-report template requires an `**Integration proof:** {integration_proof_run_id} / {integration_proof_artifact_id} at {integration_proof_digest}` line, but `integration_proof` appears nowhere in `lineage/` — the lean cutover removed those fields from `_apply_integration`. The template asks every run to print a triple the graph no longer holds, so each run must either invent one or deviate. | Delete the proof triple from the template and from the `## Lineage` block it prints into, or reinstate the fields. Sweep `references/` for other survivors of the same removal. |
| 4 | defect | ⚠️ med. | references/start-impl-finalization.md:336 | The section states that the ref sets in the Lineage block "are content digests (`sha256:…`) from `create_snapshot`, not git revisions, so they cannot be passed to `git diff` directly". On the lean root they *are* git revisions (`git:<sha>` / `git-tree:<sha>`) and `create_snapshot` no longer exists, so the instruction sends a reader around an obstacle that was removed. | Rewrite the paragraph for git-bound refs: the base and result refs in the Lineage block are exactly the commits `git diff` wants. |
| 5 | defect | 💡 low | references/lineage-v4.md | Persisting a graph write moves the code head past the head that write recorded: the review ingest pinned `git:b135439…`, and committing the three event files it produced moved the checkout to `git:40c0aae…`, so `current_refs` sits behind the working tree immediately after a successful ingress with no work in between. Nothing states this, and it is the state every subsequent flow's stale-head check reads. | Say it once in `## Authority and storage`, beside the clean-tree rule, and name which flows care (ingress does; `append` and `register-artifact` do not check git at all). |
| 6 | defect | 💡 low | impl-guide/SKILL.md | No contract states an ID format beyond the `run_*` / `art_*` / `attempt_*` / `case_*` prefixes, so every run invents its own scheme — this one chose `run_lean_root_plan_20260731`, `art_lean_defect_repair_20260731`, `attempt_lean_ingress_staging`. Two runs' IDs are therefore not comparable, and the graph's own IDs (`evt_34abea1f…`, `case_9e12a41b…`) are opaque hashes, so the invented ones are the only human-readable handles and they are inconsistent. | Either fix a scheme in the contract, or say explicitly that these IDs are arbitrary and must never be parsed. |

## Suggested Memory Updates

None — nothing personal or preference-shaped came out of this round.

## Continuation facts

- **Guide:** `art_lean_root_defects_20260731` at digest `sha256:64ef96af79bd70b2a1779501388c799acc0d152ac675fd9682da7ffe2a1bd36a`, producing run `run_lean_root_plan_r2_20260731`
- **Attempts to verify:** `attempt_lean_ingress_staging`, `attempt_lean_cli_status`
- **Cases covered by this round:** `case_9e12a41ba2267f5108723c20`, `case_2ac682b7662ff5255ffe70a0`
- **Cases still outstanding on the guide:** `case_70f57735fc7ab85112f5c53b`, `case_170425e9b3198680a10fbacd`
- **Verified ref set candidate:** `git:44833baddeced425d4853ba3cd9d455807dc6020`
- **Closure boundary:** only `/impl-verify` may set `verified_resolved`; this run set attempt work state and integration state only.
