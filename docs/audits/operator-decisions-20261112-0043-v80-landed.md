# Operator decisions — pragmatic review v80 CR-01 repaired inline and closed landed

**Generated:** 2026-11-12 00:43:00
**Source:** the standing instructions G-162 ("rob co potrzebne dla tamtej sesji przez pragmatic review, decyzje odkladaj na pozniej, a teraz rob co trzeba i wydawaj kolejne wersje") and G-175 ("zeby nie mnozyc releasow"); Mateusz's overnight instruction of 2026-11-11 ("Idę spać, deferuj decyzje na rano, nie stopuj tylko rób co się da"); the inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `40b96d136bcb587ce7b56b9969b9209878de8315`

## Context

`docs/audits/pragmatic-review-report-v80.md` CR-01 (❌ crit.): `protected_runtime_record.py`'s CLI read `--launch-context` but found the dispatch calls only through `--dispatch-calls`, so the 16.12.11 verifier, running `impl-verify/SKILL.md`'s documented admission command, wrote a `direct-protected-admission-v1` record that the staged reader refuses; the orchestrator committed the verification with a disclosed transport edit (`76fab908`). `/add-to-cycle` read its conditions at this head: nothing staged, and no wave, close-round or protected owner of this repository in flight; the 16.12.11 cycle is at O(1) with its release gate not yet run. The fix is +3/−1 in one tool file and one added test, inside `references/inline-repair.md`'s bound, committed with an `Inline-repair:` trailer after a passing targeted gate (`Ran 3456 tests in 2639.1s across 63 modules (0 failed)`). v80 Q1 to Q3 are deferred to the operator's morning review.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-221 | `/add-to-cycle` verdict and route for `docs/audits/pragmatic-review-report-v80.md#CR-01` | repaired inline and closed `landed`; released in 16.12.11 | The inline commit below and its `landed` row | Mateusz (standing instructions G-162 and G-175; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v80.md#CR-01` | landed | Mateusz (standing instructions G-162 and G-175; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | landed (G-221): the producer CLI takes the dispatch-calls path from `--launch-context` when `--dispatch-calls` is absent; `tests/test_protected_runtime_record.py` gains `test_the_launch_context_names_the_dispatch_calls_the_cli_binds` | a verifier following `impl-verify/SKILL.md` again writes a `direct-protected-admission-v1` record for a launch whose context names a dispatch-calls file | `40b96d136bcb587ce7b56b9969b9209878de8315` | From the toolkit root under measurement: `python3 -c "import json,subprocess,sys;E='/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c26-161211-20261111/records.noindex/c26-161211-w1/launch-verify/';N='/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-overhead-cuts/04987605-2793-42c9-8947-388e1b544925/subagents/workflows/wf_eefb42d9-539/agent-a1599ac7909a992b0.jsonl';out=subprocess.run([sys.executable,'tools/protected_runtime_record.py','--runtime','claude-code','--native',N,'--state',E+'verifier/state.json','--launch-context',E+'launch-context.json'],capture_output=True,text=True,check=True).stdout;print(json.loads(out)['schema'])"`. It runs the producer CLI with the documented flags only and prints the emitted record's `schema` key. This reads the JSON key `schema` exactly (a structural reading, not a substring match) | At `40b96d136bcb587ce7b56b9969b9209878de8315^`: exit 0, stdout `direct-protected-admission-v1`. At `40b96d136bcb587ce7b56b9969b9209878de8315`: exit 0, stdout `direct-protected-admission-v2` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v80.md`
- Scope: `docs/audits/pragmatic-review-report-v80.md#CR-01`
- State: `reviewed`
- Evidence: `40b96d136bcb587ce7b56b9969b9209878de8315`
- Next: `none`
