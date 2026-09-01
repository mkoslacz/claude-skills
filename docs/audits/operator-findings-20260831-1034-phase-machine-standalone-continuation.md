# Operator findings — phase-machine standalone continuation

**Generated:** 2026-08-31 10:34:42 CEST
**Source:** operator instruction of 2026-08-31 to repair the delivery phase machine through the ordinary source-report → guide → implement → verify route, after the learning-ingest Review Cycle measured the defect while trying to admit its own delivery round 2; measured against `references/review-cycle-phase-contract.py` at commit `a9527a2be51e0c517a60711323003c3198f4e0d6`
**Target:** `references/review-cycle-phase-contract.py`

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ❌ critical | delivery phase machine | `ContinuationPackageIdentity.__post_init__` validates `parent_cycle` with an unconditional `_exact_markdown_path` at line 1706, while both sibling sites that read the same field exempt the `STANDALONE_PARENT_CYCLE` sentinel `none — standalone goal` — `TerminalPackageContext.__post_init__` at line 489 and the package-context normaliser at line 560. `DeliveryPhaseMachine.rehydrate_continuation` requires `terminal_context.parent_cycle` to equal `package_identity.parent_cycle`, so for a standalone Goal package the two constraints are jointly unsatisfiable and rehydration is refused before any evidence is read. `rehydrate_continuation` documents itself as "the sole nonzero entry", so a standalone package that reaches any `stop()` — including the `StopReason.GLOBAL_GATE` stop `accept_verification` raises whenever `GlobalChecks.missing` is non-empty — has no route to the new bounded run its own stop text prescribes. Measured on this cycle: round 1 stopped on an incomplete cross-language quality block and round 2 could not be admitted, so it proceeded as an operator-authorized continuation instead. The requested outcome is that a standalone Goal package rehydrates on exactly the terms a parented one already does, with no new state store, registry or sidecar, and that a regression test covers the standalone arm end to end. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md#OP-01` | whether the two package-identity contracts agree about the standalone sentinel | From the repository root run `python3 -c 'exec('"'"'import importlib.util,sys,json\ns=importlib.util.spec_from_file_location("pc","references/review-cycle-phase-contract.py")\npc=importlib.util.module_from_spec(s);sys.modules["pc"]=pc;s.loader.exec_module(pc)\nD=dict(goal_doc="docs/impl-guides/g-goal.md",goal_sha256="0"*64,first_guide="docs/impl-guides/g.md",severity_floor=pc.SeverityFloor.MEDIUM,start_profile="default",business_criterion_ids=("BC-1",))\ndef ok(f):\n try:\n  f(pc.STANDALONE_PARENT_CYCLE);return True\n except Exception:\n  return False\nprint(json.dumps({"continuation_identity":ok(lambda p:pc.ContinuationPackageIdentity(parent_cycle=p,**D)),"terminal_context":ok(lambda p:pc.TerminalPackageContext(parent_cycle=p,entry_guide="docs/impl-guides/g.md",**D))},sort_keys=True))\n'"'"')'` and record the printed object. | `{"continuation_identity": false, "terminal_context": true}` — the two sibling contracts disagree, and the continuation arm is the one that refuses |

## Handoff
- Source: `operator instruction 2026-08-31; references/review-cycle-phase-contract.py:489, :560, :1706`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `a9527a2be51e0c517a60711323003c3198f4e0d6; the reading above printed {"continuation_identity": false, "terminal_context": true} at exit 0, and a controlled end-to-end rehydrate_continuation probe differing only in parent_cycle returned "accepted" for a parented package and refused the standalone one`
- Next: `/impl-guide docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md medium`
