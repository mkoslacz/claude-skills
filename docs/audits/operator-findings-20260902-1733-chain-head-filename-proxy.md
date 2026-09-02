*plumbrule v12.0.1*

# Operator findings — the bounded artifact name and the chain-head checker cannot both hold

**Generated:** 2026-09-02 17:33:41 CEST
**Toolkit version:** 12.0.1
**Source:** operator decision during the stranded-work-recovery repair round, after the round's implementation report was refused by a checker that no admitted card owns and no legal value for the refused field exists
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

The reader below calls the shipped predicate directly with the two real path shapes rather than
re-implementing its rule, and asserts both directions, so it cannot pass vacuously if the predicate
is renamed or its import moves.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | critical | `tests/test_report_content_contract.py` — `chain_head_violates` and `ChainHeadInImplementationReportsTests`, against `references/review-lifecycle.md`'s `## Artifact names` | **The bounded artifact-name rule and the chain-head checker are mutually unsatisfiable, so no implementation report that follows a stem-minted verification report can name its own chain head.** `references/review-lifecycle.md` now mints a lifecycle basename as `{scope-stem}-{role}-YYYYMMDD-HHMM.md`, where the stem drops every trailing `-{role}-YYYYMMDD-HHMM` group; that section states in terms that "Nothing reads ancestry out of a name" and that lineage lives in `**Source:**`. But `chain_head_violates` requires an implementation report's `Previous verification-chain head` to satisfy `head_path.startswith(f"{guide_stem}-verify-report-")`, and its own docstring names this "the filename-prefix proxy". Measured: the predicate refuses `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md` as a chain head for `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md` and accepts only the chained form the naming rule no longer mints. This is a live block, not a latent one: `start-impl/SKILL.md`'s repair contract requires `Previous verification-chain head` to equal the admitted feedback path, and the checker refuses exactly that value, so the stranded-work-recovery repair round could not write a legal report at all. The defect is narrower than "the naming rule was wrong": the rule's own delivering card, `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-7`, carried a Definition of Done bullet requiring `code_sites_deriving_lineage_from_a_filename` to read `0`, and it did read `0` — because that reader matches `split(`/`rsplit(`/`parent_guide_from_name`/`chain_from_path`/`lineage.*basename` and this site uses `startswith`, so the one call site that mattered was outside the reader's vocabulary. The verification did not catch it either, and could not: `CHAIN_HEAD_REPORT_ROLE` scopes the rule to implementation reports, so the verifier's own stem-minted report was never a subject, and the collision surfaces exactly one artifact later. Outcome: the chain-head relation is derived from the evidence the naming rule says carries it — the report's own `Source guide` and `Previous verification-chain head` fields resolved as exact paths — rather than from a filename prefix, so a stem-minted head is admitted and a head belonging to another guide is still refused. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md#OP-01` | the shipped `chain_head_violates` predicate's verdict on the two real chain-head path shapes for one real guide | `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_report_content_contract import chain_head_violates as v;G='docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md';H='docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md';O='docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939-verify-report-20260902-1555.md';print({'stem_minted_head_refused':v(G,H),'chained_head_accepted':not v(G,O)})"` — run from the repository root on a clean tracked tree | `{'stem_minted_head_refused': True, 'chained_head_accepted': True}` |

## Handoff
- Source: `operator decision` — the operator chose to repair the checker and record the collision as its own finding, rather than narrow the naming rule or omit the refused field
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `d282efa9912429318bef99d179a15ba75b25b4e7` — the reader above run at that commit returns the recorded pair; the block it describes was produced by `python3 tools/lifecycle_gate_dispatch.py --root . --path docs/impl-guides/stranded-work-recovery-impl-report-20260902-1714.md --execute`, whose `test_no_post_rule_report_violates_the_chain_head_rule` failure reads "`Previous verification-chain head` names something that is not `none` and not a verification report of this report's own guide". `IMPL-7`'s blindness was measured directly: its lineage regex returns no match against `tests/test_report_content_contract.py`, while the string `startswith(f"{stem}-verify-report-")` is present in it
- Next: `/impl-guide docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md low`
