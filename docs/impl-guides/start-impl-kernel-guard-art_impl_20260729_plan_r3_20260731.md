# Implementation Guide — non-waivable start-impl kernel budget (r3 re-bind)

- **Source:** `art_impl_20260729` / `run_impl_20260729`
- **Supersedes:** `art_start_impl_kernel_guard_plan_r2_20260731` only for
  execution binding. Its `attempt_start_impl_kernel_guard_r2_20260731` remains
  immutable at `implemented/candidate`: the dependency-audit integration moved
  the head after that attempt opened, so strict round ordering refused its
  integration. This successor re-binds unchanged work at the actual current
  head; it does not change strategy or erase the stranded attempt.
- **Planning run / guide artifact:** `run_start_impl_kernel_guard_plan_r3_20260731` /
  `art_start_impl_kernel_guard_plan_r3_20260731`
- **Source artifact digest:**
  `sha256:94c4ff66c058a4a5d10ad3e05e5d427750e7ae379b8ae5cdbd4f972e591b5012`
- **Exact guide ref:** `repo_claude_skills` / `toolkit` →
  `sha256:2e4e33dc20fdbfee2d7c13d65086419c84cf317b8a083922d87fcce93f817baa`,
  lawfully carried forward to the active graph frontier.

## Lineage

`case_b3950697f0ba9e5ae9611c8f` is the source-bound defect case for the
oversized `start-impl` packet. The r2 change is committed and tested; r3 exists
only because V4's strict attempt-head equality deliberately requires a new
binding after an intervening round moves the head.

## Workstream A — re-bind the execution-kernel ceiling

**Attempt:** `attempt_start_impl_kernel_guard_r3_20260731`
**Hypothesis ID:** `hyp_305818bffe0f6f4b` — `sha256:305818bffe0f6f4bba9eea981792f35e23480e73133db91b3db295f9bb1135d3`
**Hypothesis:** A non-waivable 35,000-byte kernel limit, enforced by the shared skill payload checker while retaining measured compiled brief evidence, will prevent the start-impl prompt packet from growing back into an unbounded execution cost.
**Root cause digest:** `sha256:b645162ae886a107449d3b14c0473a4c60b17ab139b32b293d78f8d8fff849d6`
**Root cause:** The prior reduction made start-impl small but left its 35,000-byte target only in a test; the reusable payload policy still permits the generic 88,000-byte cap and an exception path to bypass that target.

### IMPL-1: Bind the existing kernel guard at the current head

**Case ID:** `case_b3950697f0ba9e5ae9611c8f`
**Source artifact:** `art_impl_20260729`

#### What to do

1. Preserve the existing source implementation unchanged and bind it to the
   current graph head through this successor attempt.
2. Re-run the focused budget and compiled-brief tests against the committed
   guard; record current raw kernel bytes, compiled brief bytes, the 35,001-byte
   synthetic refusal and the forbidden exception refusal.
3. Integrate only this re-bound attempt with a fresh receipt. The r2 attempt
   and its unused registered receipt remain immutable evidence of the strict
   refusal; neither is edited, deleted or used as an integration proof.

#### Scope

- Files: no new product scope beyond the committed r2 implementation.
- Must not change: `start-impl/SKILL.md`, compiled brief semantics, the generic
  budget, unrelated exceptions, historical attempts, tags, or graph files.

#### Definition of Done

- [ ] The re-bound attempt starts at the graph's actual current head with the
      same hypothesis and root-cause digests as r2.
- [ ] Focused tests prove the existing 35,000-byte cap, retained brief
      measurement, 35,001-byte refusal and forbidden exception.
- [ ] A fresh integration receipt binds only the r3 attempt to the current
      code snapshot; the stranded r2 evidence remains readable and unused.

## Execution plan

No code rewrite. Record the successor attempt at the current head, replay the
focused local proof, integrate the protected r2 commit through that binding,
then independently verify this exact source case.
