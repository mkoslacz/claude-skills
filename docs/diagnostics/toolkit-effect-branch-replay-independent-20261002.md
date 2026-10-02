# Independent EFF branch validation — corrected candidate PASS

Exact candidate: `ae307dd23c0196d01ba8ac0cf471ac4766c7b452`.
Original reviewed candidate: `70b80d7e59dcda66f08af10eca08dd372e788b22`.
Original baseline: `193791946ad18ddfb796358ad884f04ab3d13856`.
Checkout: `/Users/botmateusz/.codex/worktrees/measurement-eff-validation/claude-skills`.

The checkout was clean before the explicitly authorized detached switch and remained clean at this exact candidate after all checks. Reader: fresh independent subagent `/root/effect_branch_independent`; no implementation or repository-test authorship. This report is targeted code/behavior validation, not lifecycle `impl-verify`, consumer outcome measurement, or live terminal attestation.

## Verdict

**PASS for the authorized ordinary EFF reconstruction scope. No confirmed defect remains in the reviewed surface.**

The original candidate failed independent validation because replay silently omitted competing EFF implementation and verification reports. The corrected candidate rejects both preserved, unchanged failing repositories through the actual public CLI. It also preserves ordinary completion, next-generation guide admission, the 2/2 bound, explicit same-attempt supersession and the public terminal driver's successful path.

The original failure has not been rewritten: see `validation-70b80d7e.md`, `confirmed-defect-01.md`, `priority-fork-probes.txt` and `independent-probes-first.txt`.

## Corrected-candidate checks

| Check | Result | Evidence |
|---|---|---|
| `python3 recheck_retained.py` against the exact preserved fixture histories | **5/5 actual CLI controls passed** | `corrected-retained-5.txt`, exact argv/stdout/stderr/fixture HEADs in `corrected-retained-results.json` |
| Three new repository regressions plus the existing public terminal EFF success regression | **4/4 passed**, 256.152 seconds | `corrected-authored-4.txt` |

All commands ran from the detached validation checkout using Python 3.14.5 at `/usr/local/opt/python@3.14/bin/python3.14` with inherited dependencies retained.

Exact authored selectors:

```text
python3 -m unittest -v \
  tests.test_round_close_effect_branch.EffectBranchResumeTests.test_unsuperseded_effect_implementation_is_not_silently_omitted \
  tests.test_round_close_effect_branch.EffectBranchResumeTests.test_parallel_effect_verification_is_not_silently_omitted \
  tests.test_round_close_effect_branch.EffectBranchResumeTests.test_explicit_same_attempt_effect_successor_keeps_cost_two \
  tests.test_terminal_effect_branch.TerminalEffectBranchTests.test_public_terminal_replays_effect_branch_before_independent_success
```

The external retained-fixture command was:

```text
python3 /Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-effect-branch-replay-20261002-1737/independent/recheck_retained.py
```

It independently verified:

1. The original duplicate implementation fixture now exits 1 with `effect chain omits an unsuperseded implementation report`.
2. The original parallel verification fixture now exits 1 with `effect verification chain omits a committed report`.
3. The original complete ordinary branch still exits 0, phase `outcome`, cost 2/2, empty queues, with original emission cost 1 and all seven provenance entries.
4. The original next-generation exact-source guide still exits 0, phase `implement`, three guides, spent 2/2 and no next attempt.
5. Public repair-preflight on that guide still exits 1 with `launch_admitted=false`, `reason=BOUND`.

All retained fixture HEADs and clean statuses were checked before/after. The two originally failing histories were not modified to obtain a pass.

## Review of the correction

The narrow production change adds content-based inventory reconciliation for each EFF guide. The selected verification chain must include every committed verification attributed to that guide, regardless of filename. All effective implementation reports must be consumed after validating explicit same-attempt supersession with the existing checker. Ambiguous roles/guide attribution refuse. This closes the two confirmed omission paths without importing phase state or changing cost/terminal rules.

The new tests cover an extra unsuperseded implementation, a plain-name parallel verification, and a legitimate same-attempt report successor. The latter and the independent retained completion controls preserve cost 2/2. The public terminal success regression also passed on this exact corrected candidate, preserving its report capture and final independent-owner checks in the synthetic native fixture.

## Retained original-candidate evidence and limits

The original candidate's independently executed **23/23 authored tests** and **12/14 additional independent cases** remain recorded in `validation-70b80d7e.md`; the two failures there are precisely the omission paths rechecked above. That original independent script used 24 actual CLI subprocesses plus one valid and five forged dispatch-context calls; two fresh prioritized reproductions added two CLI calls. Those original results are not mislabeled as tests executed on the corrected commit.

The original checks covered all seven completed roots; immutable corrected O1/excluded O2/genuine O4; admission cost 1/2; actual attempt 2 and idempotence; seven proofs and stale emission cost retention; public observe/preflight/dispatch; missing, duplicate, reordered, wrong-origin/package/card-map and dirty evidence; third-attempt refusal; pending effects; terminal owner, Goal and capture conditions. The corrected run was deliberately targeted to the changed inventory logic and its positive controls. The published full gate belongs to the parent's separate run and is not claimed here.

No toolkit source/tests were edited by this validator; no toolkit commits, activation, full gate or consumer operations were performed. All new writes are external scripts/logs/reports and synthetic fixture Git commits. No private phase setter, reset or bootstrap continuation was used. Terminal tests use synthetic native transport/admission fixtures, not a real model owner or product acceptance sweep.

A separate later sibling whose Source points back past a completed sibling remains **untested**; no support is claimed for that history. Same-branch next-generation source admission was tested. This scoped PASS does not attest live product success or replace the remaining consumer prerequisites.
