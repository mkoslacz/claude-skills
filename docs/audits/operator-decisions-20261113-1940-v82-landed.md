# Operator decisions — pragmatic review v82 CR-01 repaired inline and closed landed

**Generated:** 2026-11-13 19:40:00
**Source:** the standing instructions G-162 ("rob co potrzebne dla tamtej sesji przez pragmatic review, decyzje odkladaj na pozniej, a teraz rob co trzeba i wydawaj kolejne wersje") and G-175 ("zeby nie mnozyc releasow"); the consumer session `Flutter app UI finalization`'s report of 2026-11-13; the inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `4c73198d9001e75a05330df6fb7640c77774c21a`

## Context

`docs/audits/pragmatic-review-report-v82.md` CR-01 (❌ crit.): `tools/terminal_owner.py` `_returned_result` passed the terminal owner's whole native reply to `json.loads`, so an owner that wrapped its valid `review-cycle-terminal-result-v1` object in one `json` fence was refused at `--collect`, and the consumer could only pay for a second owner. `/add-to-cycle` read its conditions at this head: nothing staged, and no wave, close-round or protected owner of this repository in flight; 16.12.12 (v81 inline, G-226) is not yet released, so v82 joins it (G-175). The fix is +3 lines in one tool file and one added test, inside `references/inline-repair.md`'s bound, committed with an `Inline-repair:` trailer after a passing targeted gate (`Ran 1026 tests in 2286.9s across 37 modules (0 failed)`). The consumer recovers its terminal with `--collect` on a scratch toolkit carrying the same patch. v82 Q1 to Q3 are deferred to the operator.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-227 | `/add-to-cycle` verdict and route for `docs/audits/pragmatic-review-report-v82.md#CR-01` | repaired inline and closed `landed`; released in 16.12.12 with v81 | The inline commit below and its `landed` row | Mateusz (standing instructions G-162 and G-175; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v82.md#CR-01` | landed | Mateusz (standing instructions G-162 and G-175; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | landed (G-227): `_returned_result` reads a reply that is exactly one `json` fence as its JSON and still refuses prose outside it, two fences or another info string; `tests/test_terminal_owner.py` gains `test_claude_result_in_one_json_fence_is_collected_and_no_other_wrapping_is` | a terminal owner's valid result reply is refused at `--collect` as non-JSON | `4c73198d9001e75a05330df6fb7640c77774c21a` | From the toolkit root under measurement: `python3 -c "import json,sys;sys.path.insert(0,'.');from tools import terminal_owner as t;p='/Users/botmateusz/workspaces/szallas-apps-master/figma-parity-captures/mweb-c1/terminal-k1/context.log.jsonl';r=[json.loads(l) for l in open(p) if l.strip()];v=t._returned_result([x for x in r if x.get('type')=='result'][0]['result']);print(v['schema'],v['state'])" 2>/dev/null; echo "exit $?"`. It prints the parsed schema and state and then the integer exit status, both read whole. This is an exact structural reading, not a substring match | At `4c73198d9001e75a05330df6fb7640c77774c21a^`: stdout `exit 1` only. At `4c73198d9001e75a05330df6fb7640c77774c21a`: `review-cycle-terminal-result-v1 blocked`, then `exit 0` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v82.md`
- Scope: `docs/audits/pragmatic-review-report-v82.md#CR-01`
- State: `reviewed`
- Evidence: `4c73198d9001e75a05330df6fb7640c77774c21a`
- Next: `none`
