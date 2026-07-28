# Integration receipt — code review v4 remediation, Round 2

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `artifact_v4_plan_20260727_r2` @ `sha256:8383b315c34e645dc605f2a61c93d093850e323c8589b2e3ee414740e134336a`
- **Planning run:** `run_v4_planning_20260727_r2`
- **Integration run:** `run_v4_r2_integration_20260728`
- **Operation:** `cherry_pick`
- **Date:** 2026-07-28
- **Toolkit version:** 1.22.0

## Heads

- **Expected head set:** `repo_claude_skills`/`toolkit` @ `sha256:25c0922cb49005162743147fa631791bc18c929714b0affe82c51ef90c583d7e`
- **Result ref set:** `repo_claude_skills`/`toolkit` @ `sha256:10a57318af1cec7d48f019b26396b9230dbbdb758ae74d62ec7a2b5c87049338`

Snapshot scope: `lineage/snapshot.py` `DEFAULT_EXCLUSIONS` unioned with
`docs/audits` and `docs/impl-guides` — this project's established review scope.
140 in-scope entries at the result ref, zero of them tool caches (`.coverage`,
`.ruff_cache/`, `.mypy_cache/` were deleted before the snapshot; the snapshot
tool deliberately does not read `.gitignore`).

## Attached attempt

| Attempt | Card | Cases | Result ref set | Latest progress evidence digest |
|---|---|---|---|---|
| `attempt_v4_h_model_split` | IMPL-11 | 1 | `sha256:10a57318…` | `sha256:36d50df69765cd75f61ec7dc171433c83b2f26ec745cf6d72442207bcca09bda` |

`work_state: implemented`, `evidence_state: unverified`.

## Case scope

`case_ids` is the exact union of the attached attempt's case scope — **one
case** — computed from the graph before these bytes were written.

| # | Case | Card |
|---|---|---|
| 1 | `case_a9d349f30749ddcfe980bf98` | IMPL-11 |

With this integration the guide's full scope of 16 cases has been attempted:
15 in `evt_v4_r1_integration`, this one here. **None is closed.** Every attempt
is `evidence_state: unverified`, and only an `impl-verify`
`verification_recorded` event can set a case to `verified_resolved`.

## What moved the code

One worktree agent, sequenced last on purpose because it renumbers the line
citations that Workstreams D and G rewrote in Round 1. Its commit `e42a989` was
checked with `git merge-base --is-ancestor` against the declared base
`2b34f8b8` before the pick and applied with `git cherry-pick` — no conflicts,
9 files changed, +2,152 −1,859. Like all seven Round-1 agents it arrived at the
pre-Round-1 commit `3281b64` and recovered with `git merge --ff-only`.

No cross-file deferral was raised: the agent owned every file this card touches.

**This is the run's last round, so `## AFTER ALL CARDS`'s in-scope writes were
made before the round commit**, per `start-impl/SKILL.md` >
*The last snapshot follows the last in-scope write*. The tree this receipt pins
therefore already contains them, and no follow-up movement record is due:

- `CLAUDE.md` — the mandatory post-implementation update: the quality gate and
  its commands, MIT licensing and release tags, the implemented-unverified state
  of all 16 v4 cases, and three new gotchas this run established (below)
- `version.txt` — 1.21.0 → **1.22.0**, a minor bump confirmed by the operator
- `CHANGELOG.md` — the 1.22.0 entry, Added / Changed / Fixed, derived from the
  completed cards
- Annotated tag `v1.22.0` on the round commit `1864e06`, per the `## Versioning`
  release step Workstream G wrote this round

Round commit: `1864e06`.

## Two corrections the orchestrator made across workstream boundaries

Both are the documented "a pinned sentence and a changed behaviour collide about
once per round" case, and in both the resolution was to make the prose true
rather than to revert the behaviour:

1. **The new `## Versioning` section said "there is no CI and no git hook".**
   True when Workstream G wrote it; false by the time Workstream B's
   `.github/workflows/tests.yml` merged in the same round. IMPL-8 step 6
   anticipated exactly this and told G to write the step without CI and note the
   gap, which it did. The release step now names all three gates and says CI runs
   them on push and pull request.
2. **Its tag count was a self-staling sentence** — "the remaining 19 versions are
   tagged" would be wrong the moment this run tagged `v1.22.0`. Replaced with the
   command that answers the question, which is the same fix IMPL-16 applied to
   the contract's opening sentence one workstream over.

## Evidence at the result ref

Run by the orchestrator on the merged tree, not inherited from the agent report:

| Gate | Command | Result |
|---|---|---|
| tests | `python3 -m unittest discover -s tests -t .` | **354 tests, OK** |
| tests edited | `git status --porcelain tests/` | **empty** — the refactor is pure |
| test stdout | `python3 -m unittest discover -s tests -t . 2>/dev/null` | **0 bytes** |
| lint | `python3 -m ruff check .` | **All checks passed** |
| types | `python3 -m mypy` | **Success: no issues found in 13 source files** |
| stdlib-only | AST sweep of every `lineage/` import vs `sys.stdlib_module_names` | **no non-stdlib import** |
| coverage | `python3 -m coverage report` (branch) | **75.7%**, identical to Round 1 |
| citations | `grep -rEn '(model\|cli)\.py:[0-9]+'` over living docs | **one hit, and it is correct** |

Coverage is unchanged in total *and* in missed statements — 812 before and after
— and the split reproduces the old module's numbers exactly:
`model` + `projection_handlers` + `schema` = 367 missed / 932 branch / 271
partial, against `model.py` alone at 367 / 932 / 271 before. `cli` moved 82.9 →
82.8 on the denominator only: 36 missed statements before and after, while
removing the `if`/`elif` chain removed 40 branches.

The one surviving line-number citation is
`tests/test_lineage_v4_projection.py:58` pointing at `lineage/cli.py:50`, and
`emit`'s `print` is still on line 50 — verified, not assumed. It was left because
it lives in a test this card may not edit.

## Authority boundary

This receipt records that one attempt was implemented and cherry-picked to one
head, and that the run's release writes are in the tree it pins. It is **not**
verification: the attempt is `evidence_state: unverified`, no case outcome
changed, and nothing here may be read as `verified_resolved`. Nothing is pushed
to any remote or deployed.
