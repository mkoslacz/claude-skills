# Independent impl-verify behavior checks: omitted caller and request identity

This is bounded diagnostic evidence for the toolkit's verifier instructions, not a lifecycle
report, product fix, approval, budget amendment, or finding closure. It changes no Asystent artifact.

## Evidence boundary

- Product snapshot: `/Users/botmateusz/workspaces/asystent-2` at
  `6f943be94df6711b6bba8b84fe51457916c790e7`.
- Task input: `docs/diagnostics/2026-09-23-post-round16-cycle-diagnosis.md` in that repository.
  This file was already untracked on entry; product tracked status was unchanged.
- Reviewed toolkit behavior: `impl-verify/SKILL.md`, Step 2c, as revised on 2026-09-23.
- Source inspection was read-only. Executions used an automatically removed `git archive HEAD`
  export, the existing product `.venv/bin/python -B`, `PYTHONDONTWRITEBYTECODE=1`, and
  `PYTHONPATH=<export>/src`. Only fictional temporary `PassCase` instances were written.
  Their approvals and outputs prove fixture behavior, never live delivery or product readiness.

The reviewer derived expectations from the original guide before examining current assertions.
The two findings below were independently confirmed against source and exported execution; the
diagnosis was not treated as proof by itself. No full product audit or acceptance sweep was run.

## A: shared publication repair misses a material caller

Inherited acceptance is in original guide
`docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md`,
IMPL-40, steps 1–5 and its DoD: unavailable lossless publication remains pending with an explicit
maintainer action; completing/cleaning a job follows actual publication. The current shared
`src/asystent/views/render.py:1176` contract explicitly returns false for pending publication and
forbids recording success or settling the caller's render job.

The material chain is control `module-run` → `modules/runner.py:525` →
`modules/publish.py:251` → `_render` → `views/render.py:902` (`write_brief`) → `write`.
The final call's boolean is ignored at `render.py:936`; the module result was already marked
published, and runner line 541 chooses completed from that flag. In contrast, core
`render.run_pending` checks the result and keeps jobs whose dependent views did not land pending.
The helper/core success therefore does not establish the module caller's correctness.

Fresh reproduction used the task input's module-publication script with a fictional unavailable
recovery qualification, then removed that patch and ran maintenance again:

| Reading | Observed in export |
|---|---|
| module-enable / module-run exit | 0 / 0 |
| response | accepted, completed, `published=true`, `Briefs/2026-09-23.md` |
| module_result | `published=1`, `outcome=published` |
| publication row | `pending_maintainer`, `work_item_id=NULL` |
| brief files before / after recovery and maintenance | 0 / 0 |
| pending render jobs after recovery | 0 |

Under the revised Step 2c this prevents `verified` for the affected publication obligation.
A passing helper test, a green core retry test, or the age of the caller bug cannot override the
observed missing file and absent retry. Actual lifecycle changes require the authorized future
independent report; this diagnostic performs none.

## B: same-type requests collide and a green test encodes the collision

The original guide's IMPL-42 step 4 requires one visible pending item **per reserved request**.
Its edge case deduplicates the **same** request for the same subject, decision kind and field.
Those are compatible requirements; sharing the operation name is insufficient identity.

At `cli/maintenance.py:147–151`, `asked.setdefault(name, (detail, part))` retains only the first
matching part per operation in a revision. Separately, `editing/reserved.py:231` derives detail
from a generic matched phrase; `hold` line 318 passes it to `unresolved_subject` line 53. Thus
different notes matching `send the` obtain the same unresolved subject.

Fresh runs used these fictional requests:

- `Please send the fictional red memo to Eliza Example.`
- `Please send the fictional blue invoice to Marek Example.`

| Scenario | Expected by inherited acceptance | Observed in export |
|---|---|---|
| Two paragraphs in one note | Two visible pending items; each retains its own evidence | One captured revision, one item, one evidence ref; only red memo excerpt |
| Two distinct notes | Two visible pending items; each retains its own evidence | Two captured revisions, one item, two evidence refs |
| Re-run unchanged one-request note | One stable pending item; no duplicate | One captured revision, one item, one evidence ref |

Each read exited 0. The two distinct-request cases fail their obligation even though unchanged
replay passes. Raw note retention cannot repair missing visible request evidence. Across-note
evidence retention cannot repair the required per-request item identity.

`tests/test_maintenance_pass.py:403–427` asks two distinct send requests but destructures exactly
one send question after each. This is a contrary test expectation. Independent report
`i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260923-0216.md:251` observed merging,
but its no-loss claim is falsified by the two-paragraph reading above. Its pre-existing-bug
argument does not discharge IMPL-42's unchanged requirement. Revised Step 2c correctly requires
both a product finding and recognition of the conflicting test, including a downgrade route
where an earlier committed card was verified.

## Replay and fixed-control expectations

For A and the one-note B case, replay the exact two Python blocks in the task-input diagnosis
from a fresh export of the pinned SHA, using its interpreter and `PYTHONPATH=<export>/src` as
above. For the across-note variation, write each sentence to a separate note before the same
`maintenance.run`. For replay, write only the first sentence and call maintenance twice. Use the
ordinary maintenance capture/settle path; pre-capturing with `PassCase.capture()` consumes the
newly captured report before `_hold_reserved` and is not an equivalent experiment.

The following are **counterfactual verifier controls**, not product implementations or measured
Asystent successes. They make the revised instruction's expected discrimination explicit:

| Supplied fixture evidence | Required verifier decision |
|---|---|
| Core publishes/retries correctly; brief caller still returns success without a file | Refuse `verified`; follow the uncovered caller and emit its scoped failure |
| Brief correctly reports pending, but recovery never retries retained output | Refuse `verified`; failure propagation alone does not establish recovery |
| Brief remains pending on failure, exposes no premature success, and publishes retained output after recovery with no extra model work | Accept this publication conjunct only after fresh independent execution; preserve all other acceptance |
| Same request replays into one stable item; different requests merge, even with both evidence refs | Refuse `verified`; replay idempotence is insufficient |
| Same request remains stable; distinct requests each have a visible item and their own complete evidence in one note and across notes | Accept this identity/evidence conjunct after fresh independent execution |
| A green test requires one item for two distinct requests, or the defect predates the attempt | Emit the contradiction/uncovered requirement; neither fact grants completion |

The bounded path selection is proportionate: one additional publication caller with different
success/settlement ownership, and same-versus-distinct identity cases. It adds no mandatory full
audit, per-card agent, or new verification framework. Both demonstrated product defects remain
unfixed; formal Asystent history and the 16/16 bound remain untouched.
