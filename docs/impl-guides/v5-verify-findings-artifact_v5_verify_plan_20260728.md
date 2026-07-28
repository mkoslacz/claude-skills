# Implementation Guide — V5 verification findings

- **Source:** `docs/impl-guides/v5-remediation-verify-artifact_v5_verify_report_20260728.md`
- **Generated:** 2026-07-28
- **Severity filter:** low (both findings became cards)
- **Toolkit version:** 1.23.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_v5_verify_plan_20260728` / `artifact_v5_verify_plan_20260728`
- **Based on:** source artifact `artifact_v5_verify_report_20260728` at `sha256:0c2ba66ae683eb9f32414646111b27c56300a3db0f9c019677303bfa9784d09e`, producing run `run_v5_verify_20260728`, at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:44699a9cc2251beacca56d2f7c265f4997118995be6b6a47d6107638df6bf834`; graph frontier `evt_pc_process_plan_artifact`. Not a merged review — one raw source receipt only.
- **Cases:** `case_1eda1e9a0463317ed38d741c`, `case_967e49ac035d1c25ab02ef0e` — each card below names exactly one; each workstream's attempt scope is the union of its cards' cases.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Plans the two drifts the v5 remediation verification measured at `sha256:44699a9c…` — a fifth function crossing the 150-line threshold after the length card closed its four, which also falsified a docstring claiming to be the only one over it, and a byte-budget exception still quoting a measurement that has since moved by 7 KB.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/v5-remediation-verify-artifact_v5_verify_report_20260728.md` at content digest `sha256:0c2ba66a…`, ref set `sha256:44699a9c…` (content-addressed worktree digest, not a commit)
- **Retrieval terms:** function length threshold drift; stays-whole justification; docstring count that rots; `SKILL.md` budget exception by criterion

---

## Workstream A — Function length, measured again

**Attempt:** attempt_v5v_a_function_length
**Hypothesis ID:** hyp_ee9c5a6b522f5a99 — sha256:ee9c5a6b522f5a99d5332d909fd34228df12a4719cd263d455a1ec326e07cdaf
**Root cause digest:** sha256:206843ae0e6699a86130c8557f39c585cae1d971a09a45ae8cff553910472912

**Hypothesis:** Split ingest_findings at a named seam or record its stays-whole justification, and restate cli.parser's docstring claim as a criterion rather than a count, so the length rule stops being re-broken by the next function to grow.

**Root cause:** The length half of the size finding was bound to the four functions measured at the time, so a fifth crossing the threshold afterwards is invisible and a docstring asserting a count of one silently became false.

**Files this workstream owns exclusively:** `lineage/ingress.py`, `lineage/cli.py`.

### IMPL-1: Account for the fifth function over the threshold

**Source:** `docs/impl-guides/v5-remediation-verify-artifact_v5_verify_report_20260728.md`#1
**Case ID:** `case_1eda1e9a0463317ed38d741c`
**Source artifact:** `artifact_v5_verify_report_20260728` at `sha256:44699a9c…`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Function length, measured again
**Model:** opus

#### Context

v5's IMPL-7 bound all four functions its finding named — `ingest_review` 147, `_apply_artifact`
83, `_apply_verification` 84, and `cli.parser` 209 with a written stays-whole justification. The
verification measured them and they hold.

A fifth has since crossed. `lineage/ingress.py` `ingest_findings` is **155 lines** at the verified
ref, over the threshold and carrying no justification. `git log -L :ingest_findings:lineage/ingress.py`
puts the last change at `3e6fdb7` — the pipeline-contract round's IMPL-5 — which grew that region
from 150 to 157 lines.

It also falsified shipped code: `cli.parser`'s docstring asserts *"It is the one function in
`lineage/` over the 150-line threshold"*, which is no longer true. That is the same
enumeration-drift the v5 round fixed in prose, now living inside a docstring.

#### What to do

1. Measure first, by AST rather than by eye — the figures above are from the verified ref and the
   tree may have moved.
2. Either split `ingest_findings` at a named seam or give it a written stays-whole justification
   in its own docstring, the way `cli.parser` has one. Both are legitimate; the card requires
   that it be **accounted for**, not that it be split.
3. Restate `cli.parser`'s docstring sentence as a **criterion** rather than a count — "every other
   function was split at a named seam" survives a fifth function; "it is the one function over the
   threshold" does not.
4. Consider whether a check is worth buying here. The v5 round's own lesson was that a list
   describing something which changes every round should be derived; a test asserting *every*
   function ≥150 lines carries a justification would make this the last time this drifts.

#### Scope

- Files: `lineage/ingress.py` (`ingest_findings`), `lineage/cli.py` (`parser` docstring)
- New files: only if a seam genuinely wants one; the layering rule is that a module imports only
  downwards (`schema` → `projection_handlers` → `model`)
- Dependencies: none

#### Definition of Done

- [ ] `ingest_findings` is under the threshold **or** carries a written justification at the
      symbol, and the figure is reported
- [ ] `cli.parser`'s docstring no longer asserts a count that a sixth function would falsify
- [ ] Every function in `lineage/` at or over 150 lines is accounted for — enumerate them by AST
      and state the disposition of each, rather than only the two this card names
- [ ] If a check is added, its expected set is derived from the source, never hard-coded
- [ ] Behaviour unchanged if a split happens — prove it the way this repository proves a refactor
      pure: `lint`, `project-cases` (both forms) and `resolve` byte-identical over a copy of the
      real ledger, with the output size reported so the probe is visibly non-vacuous
- [ ] `python3 -m unittest discover -s tests -t .` passes with no test edited to accommodate a
      rename; `ruff` and `mypy` clean

#### Edge cases

- A helper extracted from `ingest_findings` must stay inside the atomic path — the ingress is
  atomic by contract, and a helper that appends independently would break that
- Renaming a public function breaks `lineage/__init__.py` `__all__` and possibly exact-string
  tests; prefer private helpers
- The purity probe is the trap here: a probe whose two sides return the same *error* proves
  nothing. Check the output is substantive before believing it

#### Test scenarios

- **Unit:** existing ingress and CLI tests pass unchanged
- **Integration:** byte-identical `lint`, `project-cases` and `resolve` over a ledger copy
- **Unit (if a check is added):** a scratch function over the threshold with no justification
  fails it

#### Dependencies

- Blocked by: none
- Blocks: nothing. **Cross-guide note:** `case_afa70a753ea3422cdc8a4763`
  (`artifact_pc_verify_plan_20260728`) and `case_81ea1b57ec63ff54ac0b1381`
  (`artifact_pc_process_plan_20260728`) both edit `lineage/cli.py`. Run the rounds sequentially.

---

## Workstream B — A budget exception that quotes a moving number

**Attempt:** attempt_v5v_b_budget_exception
**Hypothesis ID:** hyp_90021f3d96f0ac68 — sha256:90021f3d96f0ac68d7a7d87b331c1ca634da56f01eba1eebee543d11dd13f392
**Root cause digest:** sha256:538c6561cdfa605a6aeb1474a1c7c5f1bdfedfb1a7cc6fa75554621e2a3b258e

**Hypothesis:** Express the SKILL.md budget's named exception by criterion rather than by a measured byte count, so the exception cannot rot the way the figure it quotes already has.

**Root cause:** The exception inlined the measurement that justified it, and the file it describes kept growing afterwards.

**Files this workstream owns exclusively:** `references/skill-byte-budget.md`.

### IMPL-2: State the `start-impl` carve-out by criterion

**Source:** `docs/impl-guides/v5-remediation-verify-artifact_v5_verify_report_20260728.md`#2
**Case ID:** `case_967e49ac035d1c25ab02ef0e`
**Source artifact:** `artifact_v5_verify_report_20260728` at `sha256:44699a9c…`
**Severity/Priority:** 💡 low
**Workstream:** B — A budget exception that quotes a moving number
**Model:** sonnet

#### Context

`references/skill-byte-budget.md`'s `## Named exception: start-impl` argues from a measured figure
that has drifted: it states `start-impl/SKILL.md` is **69,474 bytes**; at the verified ref it is
**76,688**. The reasoning still holds — no area list, procedure-only, under the 88,000-byte cap —
so nothing is mis-permitted. But a budget document whose own measurement is stale is exactly the
failure mode this workstream existed to fix, and the v5 round's other three cards all replaced an
enumeration with a derivation.

#### What to do

1. Restate the exception by **criterion** — what makes `start-impl` exempt is that its body is one
   procedure rather than an area list, and that is what should be written.
2. Keep a measurement if it helps a reader, but mark it as a measurement with its date, so a stale
   number reads as history rather than as a claim.
3. Check the rest of the file for the same shape: any other inlined figure that describes a file
   which keeps changing.

#### Scope

- Files: `references/skill-byte-budget.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The exception is stated by criterion and remains true without editing when `start-impl`
      grows again
- [ ] Any retained figure is dated and marked as a measurement
- [ ] The file is scanned for other inlined figures of the same kind and the result reported,
      including the negative
- [ ] The 88,000-byte cap itself is untouched — it is derived from a different argument and is not
      what this card is about
- [ ] `python3 -m unittest discover -s tests -t .` passes — check whether any test pins the
      exception text before editing

#### Edge cases

- The cap's own derivation quotes `conversion-review` at 82,473 bytes; that figure is load-bearing
  for the cap argument, so decide whether it needs the same treatment or is genuinely different
- If a future skill needs a second exception, the criterion must extend without a rewrite

#### Test scenarios

- **Unit:** any exact-string pin over the exception still passes or is updated with a mutation
  probe
- **Unit:** the stated criterion is true of `start-impl/SKILL.md` at the current size

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: Function length, measured again** — IMPL-1 — files: `lineage/ingress.py`, `lineage/cli.py` — complexity: L — model: opus
- **Agent 2 — Workstream B: A budget exception that quotes a moving number** — IMPL-2 — files: `references/skill-byte-budget.md` — complexity: S — model: sonnet

### Round 2 (sequential) — Integration

- Full suite, `ruff`, `mypy`, coverage against `fail_under=73`, and
  `python3 references/lineage-v4.py lint --root .`. If workstream A split anything, the
  byte-identical CLI JSON comparison is the integration's own check, not the agent's alone.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 2 parallel | 2 | L | opus, sonnet | none |
| 2     | 1 sequential | integration | S | opus | Round 1 |

### File ownership map

| Workstream | Owns |
|---|---|
| A | `lineage/ingress.py`, `lineage/cli.py` |
| B | `references/skill-byte-budget.md` |

---

## Handoff — observations this planning run made about the pipeline

Recorded once, in `artifact_v5_process_plan_20260728`'s handoff table. Both observations — the
one-source-per-guide constraint and the undocumented fingerprint producer string — were made by
the same sequence of planning runs, and a reworded row would open a second case beside the first.
