# Implementation Guide — non-waivable start-impl kernel budget (r2)

- **Source:** `art_impl_20260729` / `run_impl_20260729`
- **Supersedes:** unregistered planning draft
  `art_start_impl_kernel_guard_plan_20260731`; its run used the current
  snapshot rather than the exact carried-forward source ref, so artifact
  registration refused before any guide or attempt was created.
- **Planning run / guide artifact:** `run_start_impl_kernel_guard_plan_r2_20260731` /
  `art_start_impl_kernel_guard_plan_r2_20260731`
- **Source artifact digest:**
  `sha256:94c4ff66c058a4a5d10ad3e05e5d427750e7ae379b8ae5cdbd4f972e591b5012`
- **Exact guide ref:** `repo_claude_skills` / `toolkit` →
  `sha256:2e4e33dc20fdbfee2d7c13d65086419c84cf317b8a083922d87fcce93f817baa`,
  lawfully carried forward to the active graph frontier.

## Lineage

`case_b3950697f0ba9e5ae9611c8f` is the source-bound defect case for the
oversized `start-impl` packet. The prior Flow work reduced the file, created a
generic 88,000-byte checker, and measured compiled briefs, but it could not
close this older source case. This guide adds the missing non-waivable guard;
it neither invents token savings nor treats a local measurement as client or
host proof.

## Workstream A — enforce the execution-kernel ceiling

**Attempt:** `attempt_start_impl_kernel_guard_r2_20260731`
**Hypothesis ID:** `hyp_305818bffe0f6f4b` — `sha256:305818bffe0f6f4bba9eea981792f35e23480e73133db91b3db295f9bb1135d3`
**Hypothesis:** A non-waivable 35,000-byte kernel limit, enforced by the shared skill payload checker while retaining measured compiled brief evidence, will prevent the start-impl prompt packet from growing back into an unbounded execution cost.
**Root cause digest:** `sha256:b645162ae886a107449d3b14c0473a4c60b17ab139b32b293d78f8d8fff849d6`
**Root cause:** The prior reduction made start-impl small but left its 35,000-byte target only in a test; the reusable payload policy still permits the generic 88,000-byte cap and an exception path to bypass that target.

### IMPL-1: Make the start-impl kernel cap enforceable and non-exemptable

**Case ID:** `case_b3950697f0ba9e5ae9611c8f`
**Source artifact:** `art_impl_20260729`

#### What to do

1. Add one exported `START_IMPL_KERNEL_CAP_BYTES = 35_000` policy constant in
   the shared checker. Measure raw UTF-8 bytes of only `start-impl/SKILL.md`
   after all normal profiles are compiled, and emit a dedicated failure when
   the cap is exceeded even if the generic 88,000-byte budget remains green.
2. Refuse any policy exception for `start-impl`; it cannot use the generic
   overflow-exception mechanism. Keep the global budget and generic exception
   rules unchanged for every other skill.
3. Keep the real compiled worker-brief measurement in every checker result,
   including a kernel-cap failure, so the guard proves bounded source input
   without dropping the execution payload evidence.
4. Add focused real-fixture and synthetic 35,001-byte tests, a forbidden
   exception test, and stable JSON/Markdown output assertions. Replace the
   stale historical exception wording in the budget reference and `CLAUDE.md`.

#### Scope

- Files: `tools/skill_payload_budget.py`, `tests/test_skill_payload_budget.py`,
  `tests/test_start_impl_execution_contract.py`,
  `references/skill-byte-budget.md`, and `CLAUDE.md`.
- Must not change: `start-impl/SKILL.md` content, compiled worker-brief
  semantics, the generic 88,000-byte limit, or unrelated skill exceptions.

#### Definition of Done

- [ ] The current raw `start-impl/SKILL.md` is at or below 35,000 bytes and a
      35,001-byte synthetic version fails even below the global limit.
- [ ] No policy record can grant `start-impl` an overflow exception.
- [ ] The failure result still contains the actual compiled brief measurement;
      existing real-fixture brief bytes remain deterministically measured.
- [ ] JSON and Markdown identify the kernel cap without changing other skill
      budget semantics.
- [ ] Focused tests, checker command, full Python suite, Ruff and mypy pass.

#### Test scenarios

- current repository fixture and deterministic compiled brief;
- synthetic 35,001-byte `start-impl` under the generic cap;
- syntactically valid but forbidden `start-impl` exception;
- stable JSON/Markdown reporting and unchanged generic exception handling.

## Execution plan

One isolated local workstream. It may run alongside the dependency-audit card
because ownership does not overlap. Integrate the protected commit into a
fresh snapshot and independently run `impl-verify` for this exact source case.
