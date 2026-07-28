# Implementation Guide — Pipeline contract verification finding

- **Source:** `docs/impl-guides/pipeline-contract-verify-artifact_pc_verify_report_20260728.md`
- **Generated:** 2026-07-28
- **Severity filter:** low (the single finding became a card)
- **Toolkit version:** 1.23.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_pc_verify_plan_20260728` / `artifact_pc_verify_plan_20260728`
- **Based on:** source artifact `artifact_pc_verify_report_20260728` at `sha256:de76d46bdf702de9a58c1496eaead17e80139b12c596c92e05d010b6a58f78f1`, producing run `run_pc_verify_20260728`, at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:44699a9cc2251beacca56d2f7c265f4997118995be6b6a47d6107638df6bf834`; graph frontier `evt_v5_verify_plan_artifact`. Not a merged review — one raw source receipt only.
- **Cases:** `case_afa70a753ea3422cdc8a4763` — the single card below names it; the workstream's attempt scope is exactly that case.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Plans the one gap the pipeline-contract verification found at `sha256:44699a9c…` — IMPL-1 fixed and guarded the silent proposal item loss but skipped the DoD bullet that asked it to inventory the sibling `request.get(key, [])` call sites, leaving `run_ingest_findings` and `run_ingest_merged_review` examined by nobody and their exploitability unestablished.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/pipeline-contract-verify-artifact_pc_verify_report_20260728.md` at content digest `sha256:de76d46b…`, ref set `sha256:44699a9c…` (content-addressed worktree digest, not a commit)
- **Retrieval terms:** silent request default inventory; absence test over call sites; ingest-findings unknown key; ingest-merged-review unknown key

---

## Workstream A — The inventory that would have found the siblings

**Attempt:** attempt_pcv_a_request_defaults
**Hypothesis ID:** hyp_1d1c4892ce48568b — sha256:1d1c4892ce48568bf4d9bf849516032ef7cb1119a966af58a35347c5e971f8aa
**Root cause digest:** sha256:83989eea0db3fc578afac4db75e343dc7c7a29e740e0b953da85d349a5566b10

**Hypothesis:** Complete the site inventory IMPL-1's DoD asked for and guard it with an absence test over every silent request.get default in cli.py, so the remaining handlers are examined rather than assumed.

**Root cause:** The inventory bullet was the part of the card that would have found the sibling sites, and it was the part that got skipped.

**Files this workstream owns exclusively:** `lineage/cli.py`,
`tests/test_lineage_v4_validation.py`.

### IMPL-1: Finish the silent-default inventory and guard it

**Source:** `docs/impl-guides/pipeline-contract-verify-artifact_pc_verify_report_20260728.md`#1
**Case ID:** `case_afa70a753ea3422cdc8a4763`
**Source artifact:** `artifact_pc_verify_report_20260728` at `sha256:44699a9c…`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — The inventory that would have found the siblings
**Model:** opus

#### Context

The pipeline-contract IMPL-1's DoD required every other silent `request.get(key, [])` in
`lineage/cli.py` to be listed in the report, precisely so someone would look at the siblings. Five
sites exist at the verified ref:

- `cli.py:515` `run_ingest_proposal` — the one that card fixed, and it carries a comment
  explaining why its `[]` default is now safe;
- `cli.py:411` `run_ingest_review` — carried as the implementation report's finding 3, and planned
  as `case_81ea1b57ec63ff54ac0b1381` in `artifact_pc_process_plan_20260728`;
- `cli.py:536` `run_ingest_findings` — **listed nowhere**;
- `cli.py:557` and `:558` `run_ingest_merged_review` (`source_artifacts`, `presentation_rows`) —
  **listed nowhere**.

Whether the three unlisted sites are independently exploitable is **unestablished**. The
verification attempted a probe against `ingest-findings` and it was refused earlier in the
pipeline for an unrelated reason, settling nothing — which is exactly why the inventory matters:
it was the step that would have answered the question.

This is the project's own recorded gotcha recurring — *a fix that names its sites will be
incomplete* — and the fourth instance, the first where the DoD asked for the inventory and the
inventory is what got dropped.

#### What to do

1. **Do the inventory.** For each of the three unlisted sites, establish whether a misnamed or
   absent key can produce a `complete` result with zero cases or zero projections. Reproduce, do
   not reason: build the request and run it.
2. Fix or explicitly exempt each, with the reason recorded. An empty list may be legal for some of
   these — `ingest-merged-review` with no presentation rows may be meaningless, while an empty
   findings list is legal for a review. Decide per site rather than by analogy.
3. **Guard it with an absence test**, not with a fix in the file you touched: assert across
   `lineage/cli.py` that every `request.get(<key>, [])` or `request.get(<key>, {})` is either
   whitelist-protected or named in an exemption list with its reason. Assert by **containment**,
   never against a count of five — the count will change.
4. Coordinate with `case_81ea1b57ec63ff54ac0b1381`, which fixes `run_ingest_review`'s half in a
   different guide and may land first. If its mechanism generalizes, reuse it; do not build a
   second one.

#### Scope

- Files: `lineage/cli.py`, `tests/test_lineage_v4_validation.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] All three unlisted sites are examined, and the finding for each is recorded — including
      "this one is safe, because…"
- [ ] Each is fixed or exempted with a stated reason; no site is left undecided
- [ ] An absence test asserts the property across every silent default in `lineage/cli.py`, by
      containment rather than against a hard-coded count
- [ ] The absence test is mutation-checked: add a scratch unguarded `request.get(key, [])`,
      confirm the failure names it, remove
- [ ] Reproductions are recorded with actual command output, not described
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- `request.get("expected_graph_heads", request.get("expect"))` is an alias, not a silent default —
  the test must not flag it, and the distinction needs stating
- An empty `findings` list is legal for a review and illegal for a proposal; the guard is about
  the **unknown key**, not about emptiness, and conflating the two would break a legal path
- A site may be unreachable from the CLI at all; that is an exemption with a reason, not a fix

#### Test scenarios

- **Unit:** each of the three sites, driven with a misnamed key → the decided behaviour, asserted
- **Unit:** the absence test passes on the current tree
- **Unit (mutation):** a scratch unguarded default → the absence test fails, naming the line

#### Dependencies

- Blocked by: none, but see step 4 — `case_81ea1b57ec63ff54ac0b1381` is the neighbouring half
- Blocks: nothing. **Cross-guide note:** `lineage/cli.py` is also touched by
  `artifact_pc_process_plan_20260728` workstream A and `artifact_v5_verify_plan_20260728`
  workstream A. Run the rounds sequentially.

---

## Execution plan

### Round 1

- **Agent 1 — Workstream A: The inventory that would have found the siblings** — IMPL-1 — files: `lineage/cli.py`, `tests/test_lineage_v4_validation.py` — complexity: M — model: opus

### Round 2 (sequential) — Integration

- Full suite, `ruff`, `mypy`, coverage against `fail_under=73`, and
  `python3 references/lineage-v4.py lint --root .`.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 1 | 1 | M | opus | none |
| 2     | 1 sequential | integration | S | opus | Round 1 |

### File ownership map

| Workstream | Owns |
|---|---|
| A | `lineage/cli.py`, `tests/test_lineage_v4_validation.py` |

---

## Handoff — observations this planning run made about the pipeline

Recorded once, in `artifact_v5_process_plan_20260728`'s handoff table, for the same reason stated
there: a reworded row opens a second case beside the one it meant to continue.
