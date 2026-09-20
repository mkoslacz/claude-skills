# Session learnings — asystent cycle repair

**Generated:** 2026-09-20 21:15:37 CEST
**Toolkit version:** 15.1.0
**Target repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** argument (`--skills-root /Users/botmateusz/workspaces/claude/claude-skills`)

## Evidence scope

This invocation covers the original toolkit implementation and the two supplied full-gate logs, not the subsequent release. The historical subjects were version 15.0.0 at `ceac0e43659b546d87d58de04a4319dab12cf12a` and `c5e7553831b6e0243e44b3ce194814f5e386eda5`. The displayed version was read at emission. There is no sessionwide command census or inferred per-agent history. No asystent-2 file or product command was opened or executed by this invocation.

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---|---|---|
| gate log | `/tmp/claude-skills-full-gate.log` | 687977 | `wc -c -- '/tmp/claude-skills-full-gate.log' '/tmp/claude-skills-full-gate-final.log' '/Users/botmateusz/workspaces/claude/claude-skills/docs/diagnostics/20260920-1728-asystent-cycle-repair.md'` | readable; bounded searches |
| gate log | `/tmp/claude-skills-full-gate-final.log` | 5815 | same exact wc command above | readable; bounded searches |
| committed proof | `a6c2a292804dedb872586c54f6aba802f35ac8d8:docs/diagnostics/20260920-1728-asystent-cycle-repair.md` | 8334 | `git cat-file -s a6c2a292804dedb872586c54f6aba802f35ac8d8:docs/diagnostics/20260920-1728-asystent-cycle-repair.md` | exists at exact commit; inspected |
| persisted gate timing | `/Users/botmateusz/.local/state/plumbrule/gate-timings.jsonl` | 3590141 | `wc -c -- '/Users/botmateusz/.local/state/plumbrule/gate-timings.jsonl'` | readable; bounded two-commit filter |
| transcript; workflow journal; launch records; durable failure register | not supplied | not measured | not run: no supplied paths | unavailable; claim boundary |

The bounded summary command `rg -n --max-count 100 --max-columns 700 --max-columns-preview -- 'modules|Ran |FAILED|FAIL:|ERROR:|PASS|SUCCESS|Summary|elapsed|total|Total|run_id' '/tmp/claude-skills-full-gate.log' '/tmp/claude-skills-full-gate-final.log'` measured **279.6 seconds / 4 failed modules** and **307.4 seconds / 0 failed modules**, with **3,669 tests / 60 modules** each. Raw FAIL counts include subtest records and are not failed-module counts.

Existing timing was consumed without rerunning a gate. `rg --count-matches -- '"commit": "(ceac0e43659b546d87d58de04a4319dab12cf12a|c5e7553831b6e0243e44b3ce194814f5e386eda5)"' '/Users/botmateusz/.local/state/plumbrule/gate-timings.jsonl'` returned **120** module records. Bounded commands `rg -n --max-count 4 -- '"commit": "(ceac0e43659b546d87d58de04a4319dab12cf12a|c5e7553831b6e0243e44b3ce194814f5e386eda5)"' '/Users/botmateusz/.local/state/plumbrule/gate-timings.jsonl'` and `rg -n --max-count 2 -- '"commit": "c5e7553831b6e0243e44b3ce194814f5e386eda5"' '/Users/botmateusz/.local/state/plumbrule/gate-timings.jsonl'` captured runtime-module durations **172.140** and **198.661 seconds** with `inflight_at_start: 0`, `jobs: 12`, and host `load_before` **1.359375** and **3.441895**. Duration differences alone do not establish slowdown or duplication.

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | observed | `rg --count-matches -- '^Ran 3669 tests' '/tmp/claude-skills-full-gate.log' '/tmp/claude-skills-full-gate-final.log'`; `git diff --name-only ceac0e43659b546d87d58de04a4319dab12cf12a c5e7553831b6e0243e44b3ce194814f5e386eda5 -- tests tools references` | 2 full summaries; 3669 tests / 60 modules each; 9 changed test/fixture files | verification: relevant regression state changed between integration checkpoints. No duplication established. |
| stale dispatch base | none observed in the supplied evidence | `rg --count-matches --include-zero -- '(^&#124;[[:space:]])(dispatch_id&#124;agent_id&#124;reasoning_effort&#124;model_override&#124;launch_rung&#124;declared_test_scope&#124;declared_base)(:&#124;=&#124;[[:space:]])' '/tmp/claude-skills-full-gate.log' '/tmp/claude-skills-full-gate-final.log'` | 0 matching records in each supplied gate log | No declared dispatch base or per-agent launch evidence; no mismatch inferred. |
| repeated research | none observed in the supplied evidence | `rg --count-matches --include-zero -- '(^&#124;[[:space:]])(dispatch_id&#124;agent_id&#124;reasoning_effort&#124;model_override&#124;launch_rung&#124;declared_test_scope&#124;declared_base)(:&#124;=&#124;[[:space:]])' '/tmp/claude-skills-full-gate.log' '/tmp/claude-skills-full-gate-final.log'` | 0 matching records in each supplied gate log | No transcript or research journal: no repeated question/state/consumer can be established. |
| serialization | none observed in the supplied evidence | `rg --count-matches --include-zero -- '(^&#124;[[:space:]])(dispatch_id&#124;agent_id&#124;reasoning_effort&#124;model_override&#124;launch_rung&#124;declared_test_scope&#124;declared_base)(:&#124;=&#124;[[:space:]])' '/tmp/claude-skills-full-gate.log' '/tmp/claude-skills-full-gate-final.log'` | 0 matching records in each supplied gate log | Module timing does not establish agent dependencies or overlapping ownership. |
| knowledge in prompts instead of skills | none observed in the supplied evidence | `rg --count-matches --include-zero -- '(^&#124;[[:space:]])(dispatch_id&#124;agent_id&#124;reasoning_effort&#124;model_override&#124;launch_rung&#124;declared_test_scope&#124;declared_base)(:&#124;=&#124;[[:space:]])' '/tmp/claude-skills-full-gate.log' '/tmp/claude-skills-full-gate-final.log'` | 0 matching records in each supplied gate log | No prompt corpus: repairs do not prove repeated prompting during this session. |
| committed invocation drift | observed | `git show a6c2a292804dedb872586c54f6aba802f35ac8d8:docs/diagnostics/20260920-1728-asystent-cycle-repair.md &#124; rg -n --max-count 40 -- 'Reproduce&#124;python3&#124;test_&#124;Handoff&#124;Next:&#124;preflight&#124;replay&#124;full run&#124;repeated successfully'`; `python3 -m unittest --help`; static AST command below | 1 explicit recipe; 6 valid targets / 5 existing files; 0 optional flags | current. Target: toolkit checkout. Owning skill: start-impl/SKILL.md targeted-test routing; argument grammar: local Python unittest. Recipe not executed. |
| declared test scope | none observed in the supplied evidence | `rg --count-matches --include-zero -- '(^&#124;[[:space:]])(dispatch_id&#124;agent_id&#124;reasoning_effort&#124;model_override&#124;launch_rung&#124;declared_test_scope&#124;declared_base)(:&#124;=&#124;[[:space:]])' '/tmp/claude-skills-full-gate.log' '/tmp/claude-skills-full-gate-final.log'` | 0 matching records in each supplied gate log | No per-agent role/scope evidence: no writer breach or per-agent count inferred. |
| launch rung | none observed in the supplied evidence | `rg --count-matches --include-zero -- '(^&#124;[[:space:]])(dispatch_id&#124;agent_id&#124;reasoning_effort&#124;model_override&#124;launch_rung&#124;declared_test_scope&#124;declared_base)(:&#124;=&#124;[[:space:]])' '/tmp/claude-skills-full-gate.log' '/tmp/claude-skills-full-gate-final.log'` | 0 matching records in each supplied gate log | No per-agent model/effort or inheritance source; no rung or fan-out comparison inferred. |
| holistic pass | observed | `rg --count-matches --include-zero -- '^FAIL:' '/tmp/claude-skills-full-gate.log' '/tmp/claude-skills-full-gate-final.log'`; `git show a6c2a292804dedb872586c54f6aba802f35ac8d8:docs/diagnostics/20260920-1728-asystent-cycle-repair.md &#124; rg -n --max-count 40 -- 'Reproduce&#124;python3&#124;test_&#124;Handoff&#124;Next:&#124;preflight&#124;replay&#124;full run&#124;repeated successfully'` | 13 raw FAIL records in first log; 0 in final; 4 then 0 failed modules | No failure register supplied: use bounded gate-log fallback. Observed stale contract/assertion-subject failures and their fixes are unclassified residue; none proves a named enforcement class. No new lens proposal. |

Committed invocation check: exact artifact `a6c2a292804dedb872586c54f6aba802f35ac8d8:docs/diagnostics/20260920-1728-asystent-cycle-repair.md` exists, measured **8,334 bytes**. Its explicitly prescribed reproduction recipe is inert evidence below. Historical snippets and prose naming replay/preflight are not additional commands. Local `python3 -m unittest --help` accepts any number of module/class/method operands; six are present, with no required or observed optional flags.

```text
python3 -m unittest \
  tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_open_target_iv_admits_the_repair_it_orders_before_the_replan \
  tests.test_round_close.RoundCloseReplayTests.test_eleven_attempt_metadata_correction_preflight_then_real_replay \
  tests.test_round_close.RoundCloseReplayTests.test_metadata_correction_cannot_reset_cost_or_rewrite_requirements \
  tests.test_round_evidence.RoundEvidenceTests.test_review_added_product_callsite_requires_recomposed_agent_ownership \
  tests.test_measurement_corrections \
  tests.test_report_preflight
```

The following exact static AST check ran without importing test modules. Each operand printed `exists=True` and `target=True`; it checked all five unique files and all four named methods in the stated toolkit target. No test recipe was run.

```sh
python3 - <<'PY'
import ast
from pathlib import Path
root=Path('/Users/botmateusz/workspaces/claude/claude-skills')
targets=[('tests/test_review_cycle_phase_contract.py','EvidenceAndTransitionTests','test_open_target_iv_admits_the_repair_it_orders_before_the_replan'),('tests/test_round_close.py','RoundCloseReplayTests','test_eleven_attempt_metadata_correction_preflight_then_real_replay'),('tests/test_round_close.py','RoundCloseReplayTests','test_metadata_correction_cannot_reset_cost_or_rewrite_requirements'),('tests/test_round_evidence.py','RoundEvidenceTests','test_review_added_product_callsite_requires_recomposed_agent_ownership'),('tests/test_measurement_corrections.py',None,None),('tests/test_report_preflight.py',None,None)]
for rel,cls,method in targets:
 p=root/rel
 exists=p.is_file()
 found=exists
 if cls:
  tree=ast.parse(p.read_text())
  found=any(isinstance(c,ast.ClassDef) and c.name==cls and any(isinstance(m,ast.FunctionDef) and m.name==method for m in c.body) for c in tree.body)
 print(rel, 'exists='+str(exists), str(cls),str(method),'target='+str(found))
print('test_arguments',len(targets),'expected_any_nonnegative','flags_required',0,'flags_observed',0)
print('version', (root/'version.txt').read_text().strip())
PY
```

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---|---|
| Full integration gate after contract-test alignment | verification | `rg --count-matches -- '^Ran 3669 tests' '/tmp/claude-skills-full-gate.log' '/tmp/claude-skills-full-gate-final.log'`; `git diff --name-only ceac0e43659b546d87d58de04a4319dab12cf12a c5e7553831b6e0243e44b3ce194814f5e386eda5 -- tests tools references`; `git show a6c2a292804dedb872586c54f6aba802f35ac8d8:docs/diagnostics/20260920-1728-asystent-cycle-repair.md &#124; rg -n --max-count 40 -- 'Reproduce&#124;python3&#124;test_&#124;Handoff&#124;Next:&#124;preflight&#124;replay&#124;full run&#124;repeated successfully'` | 2 runs; 9 changed files; 4 → 0 failed modules | The exact committed proof binds the rerun to corrected stale assertions, independent review and a new integration checkpoint. Relevant state and decision checkpoint changed; command equality is not waste. |

No other repetition is claimed. Independent review is retained as proof provenance; absent launch records do not support a separately counted reviewer/command population.

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | contract-location-and-freeze-regressions | tests/test_continuous_mode_contract.py; tests/test_lightweight_contract.py; tests/test_prototype_delivery_handoff_contract.py; tests/test_skill_behaviour.py | `git diff --name-only ceac0e43659b546d87d58de04a4319dab12cf12a c5e7553831b6e0243e44b3ce194814f5e386eda5 -- tests tools references`; `rg --count-matches --include-zero -- '^FAIL:' '/tmp/claude-skills-full-gate.log' '/tmp/claude-skills-full-gate-final.log'` | 13 raw failure records / 4 modules before correction; 0 after | verification | Retain current owning-reference assertions and explicit frozen-contract updates when phase instructions move; preserve executable refusal controls. Already applied here; this retrospective alone does not reopen work. | A changed-contract checkpoint detects stale tests, then independently reviewed alignment clears the full gate without weaker floors. | `rg --count-matches --include-zero -- '^FAIL:' '/tmp/claude-skills-full-gate.log' '/tmp/claude-skills-full-gate-final.log'` | First log 13; final 0; no same-state duplication demonstrated. |

## Empty lenses

- Stale dispatch base: no declared base supplied; the exact bounded absence command in its row returned zero matches in each gate log.
- Repeated research: no transcript or research journal supplied; the same zero-match search cannot establish repeated questions or consumers.
- Serialization: no dependency/ownership journal supplied; module contention is not agent scheduling evidence.
- Knowledge in prompts instead of skills: no prompt corpus supplied; zero matching launch records supplies no repeated-rule evidence.
- Declared test scope: no per-agent launch scope supplied; no writer breach or agent invocation count inferred from aggregate logs.
- Launch rung: no per-agent model/effort or inheritance source supplied; zero matching records is an evidence limit, not an inferred rung.
