# Operator decisions — v106 CR-01 admitted into 16.12.27 and closed landed

**Generated:** 2026-11-25 19:25:51
**Source:** Mateusz's answer in this session's chat on 2026-11-25 to a /guide-me walkthrough, quoted verbatim: "D1-A" (v106 CR-01 through the P1 targeted-gate route, into 16.12.27), under the standing G-162 and G-175
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `10d630acc72a9a20377c639766c192567efbeaa1`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-285 | Route for `docs/audits/pragmatic-review-report-v106.md#CR-01`, outside the inline bound (+2/−39, not adds-only) | an operator-confirmed `landed` deletion through `--commit-index --targeted-gate` (the P1 clause of `references/inline-repair.md`), in 16.12.27 (D1-A) | the commit below and its `landed` row | Mateusz ("D1-A", 2026-11-25) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v106.md#CR-01` | landed | Mateusz (G-285, "D1-A") | landed (G-285): the vacuous prospective sweep and its boundary companion are deleted from `SourceFindingScopeFloorTests`; the reader and its round-17/18 tests stay | a guide's card again omits a source finding's Area file and a verified card regresses for it | `10d630acc72a9a20377c639766c192567efbeaa1` | From the repository root run `python3 -c "import ast;m=ast.parse(open('tests/test_runtime_execution_contract.py').read());print(sum(1 for c in m.body if isinstance(c,ast.ClassDef) and c.name=='SourceFindingScopeFloorTests' for f in c.body if isinstance(f,ast.FunctionDef) and f.name in {'test_every_guide_after_the_rule_satisfies_the_source_finding_reader','test_the_boundary_guide_is_outside_the_prospective_sweep'}))"` — exact structural reading of the module AST, no substring proxy | At `10d630acc72a9a20377c639766c192567efbeaa1^`: `2`. At `10d630acc72a9a20377c639766c192567efbeaa1`: `0` (the commit's targeted gate, `Ran 3395 tests in 3301.5s across 59 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v106.md`
- Scope: `docs/audits/pragmatic-review-report-v106.md#CR-01`
- State: `reviewed`
- Evidence: `10d630acc72a9a20377c639766c192567efbeaa1`
- Next: `none`
