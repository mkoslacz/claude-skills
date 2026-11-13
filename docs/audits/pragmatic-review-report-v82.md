# Pragmatic Review — v82

## Review moment
- **Date:** 2026-11-13 18:20:57
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 4c9dc52ab57e34dac388586cef300a63ee6f8b06 — docs: G-226 — v81 CR-01 repaired inline and closed landed
- **Scope:** one subject from the consumer session "Flutter app UI finalization" (szallas-apps, toolkit 16.12.11, 2026-11-13). The Claude terminal owner returned a valid result, and `round_close.py terminal --collect` refused it as non-JSON. Code read: `tools/terminal_owner.py` `_returned_result`, `_validated_result`, `_claude_native_result`, `_native_result`, `collect`, `validate_context`, `instruction` (the "Return only JSON" sentence), `_validate_bootstrap`, `_bootstrap_commands`, `_read_source_grant` and `_require_claude_model_evidence`; `tools/round_close.py` the `terminal` CLI arm; `tools/implementation_authorship.py` `payload`; `tools/outcome_measurement_recovery.py` `_json` and its `last_agent_message` read; `tools/wave_driver.py` `_workflow_final_reply` and `_workflow_final_text`; `tools/delegated_routing.py` the launcher return reader; `tools/codex_native.py` `final_message`. Text read: `references/inline-repair.md`. Consumer evidence, read only and copied before parsing: `/Users/botmateusz/workspaces/szallas-apps-master/figma-parity-captures/mweb-c1/terminal-k1/` (`context.json`, `context.log.jsonl`, `context.prompt.txt`, `terminal-calls.json`, `terminal-native.json`, `terminal-collect.out`, `terminal-launch.out`).
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.11

## Summary

The terminal owner's final reply is one ```` ```json ```` fence and nothing else. The JSON inside it passes every check `collect` makes. `_returned_result` hands the whole reply to a bare `json.loads`, so `collect` refuses a correct verdict at its first character. The consumer has no route forward on stock 16.12.11: the context already records its one launch, and a fresh context means paying for another Opus owner run that may wrap its reply the same way. The toolkit already reads exactly this shape elsewhere: `implementation_authorship.payload` accepts a text whose only CommonMark token is a `fence` with info `json`. The honest subtraction is to remove the second, stricter grammar from the reader with the same predicate. That is +3 lines in `tools/terminal_owner.py`, and it fits the inline bound. A read-only replay shows that the patched toolkit would collect the retained session with no relaunch. Tightening the owner's instruction instead would break that recovery, because `collect` re-derives the instruction and requires it to be byte-identical to the launched one.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/terminal_owner.py` `_returned_result` (its bare `json.loads(text)`, reached from both `_claude_native_result` and the Codex `_native_result`). Test home: `tests/test_terminal_owner.py` `TerminalOwnerTests` | **Two grammars read one JSON payload, and the owner's reply meets the stricter one.** The owner's final native reply is 10,967 bytes. Its first line is ```` ```json ````, its last line is ```` ``` ````, and it contains exactly 2 fence markers and no text outside them. That text is identical to the runtime's `result` row in `context.log.jsonl`, which has `subtype: success`. Stock `json.loads` fails at `line 1 column 1 (char 0)`, and `collect` raised `independent owner refused or returned non-JSON: "```json\n{\n  \"schema\": \"review-cycle-terminal-result-v1\", …` (`terminal-collect.out`). The instruction does say "Return only JSON with schema='review-cycle-terminal-result-v1'" (`instruction`, line 839 at `4c9dc52a`; prompt offset 60286). But a CommonMark reading of one JSON fence is already a toolkit grammar: `implementation_authorship.payload` admits a text whose tokens are exactly one `fence` with info `json`. Measured cost: one Opus 5.5/high owner run (200,330 ms, 26 turns, 25 tool calls, `total_cost_usd` 2.2506, 2,393,248 cache-read tokens) whose verdict cannot be collected. The context holds its one recorded launch, so the only stock route is a fresh terminal context and a second paid owner, with the same reply habit. Run 1 in `test.log` reproduces the consumer's refusal through `collect` on the protocol fixture | Nothing a caller relies on. A reply that is not exactly one `json` fence takes the old path unchanged: prose before or after a fence, two fences, a `python` or bare fence, and a fenced non-JSON refusal all still raise the same quoted `non-JSON` refusal (subtests in the new test). Raw JSON tokenises as a paragraph and is read exactly as before. The fence content then meets the same `_validated_result`, bootstrap, gate-adjudication, pair-floor, binding and phase-machine checks. `test_claude_protocol_refusal_preserves_reason_without_terminal_publication` and five more named Claude/Codex collect tests pass with the fix (`test.log`) | None found. `git log -S"returned non-JSON" -- tools/terminal_owner.py` returns only `fd8b95fb` (2026-09-23, "Make Claude terminal bootstrap executable inside its read-only sandbox"). Its purpose is to quote an owner's prose refusal instead of a decoder exception, and the code comment says the same. I searched `CLAUDE.md`, `docs/diagnostics` and `docs/audits` for "non-JSON", "json fence" and "code fence" against a returned owner reply, and none records a decision to refuse a fenced reply. v49–v81 hold no terminal-owner reply finding (`grep -il "terminal owner"` finds v53, v63 and v73, which cover replay, the stall window and test runtime) | Remove the second grammar: before `json.loads`, parse the reply with `markdown_it.MarkdownIt()`, which this module already imports. When the tokens are exactly one `fence` whose info is `json`, which is `implementation_authorship.payload`'s own predicate, read that token's content. Any other shape is read as before. Prototype `fix.patch`: +3/−0 in `tools/terminal_owner.py`, +44/−0 add-only in `tests/test_terminal_owner.py`. No `SKILL.md` or reference edit, and no change to `instruction()` |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v82.md#CR-01` | The exit status and stdout of the toolkit's own `_returned_result` applied to the consumer's retained native result text. This is the exact string `collect` passes to it: the `result` row equals the transcript's final text, as verified in the recovery proof | From the toolkit root under measurement: `python3 -c "import json,sys;sys.path.insert(0,'.');from tools import terminal_owner as t;p='/Users/botmateusz/workspaces/szallas-apps-master/figma-parity-captures/mweb-c1/terminal-k1/context.log.jsonl';r=[json.loads(l) for l in open(p) if l.strip()];v=t._returned_result([x for x in r if x.get('type')=='result'][0]['result']);print(v['schema'],v['state'])" 2>/dev/null; echo "exit $?"`. It prints the parsed schema and state and then the integer exit status, both read whole. This is an exact structural reading, not a substring match | At `4c9dc52a`: stdout `exit 1` only. With `fix.patch` applied: `review-cycle-terminal-result-v1 blocked`, then `exit 0` |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The "Return only JSON with schema=…" instruction sentence (`instruction()`, `tools/terminal_owner.py` line 839 at `4c9dc52a`) | 0 bytes of change proposed | `validate_context` re-derives `instruction(machine, …)` at every `collect` and refuses `instruction differs from the driver-owned task` unless it is byte-identical to the launched `request["instruction"]`. Rewording it, for example to "no Markdown fence", would make every retained context launched before the change uncollectable, the consumer's K1 context included. The recovery proof's `validate_context … passed` line depends on this text staying unchanged | `sed -n 640,653p tools/terminal_owner.py`; `scratch/probe/recovery.out` |
| `_returned_result`'s quoted-refusal path (`fd8b95fb`) | 8 lines | It preserves an owner's actual prose refusal as data. It still fires for every shape except one whole `json` fence | `test_claude_protocol_refusal_preserves_reason_without_terminal_publication` passes in run 2 |
| `outcome_measurement_recovery`'s bare `_json(last_agent_message)` (line 1376) | 1 call | It is the same latent class on the Codex not-read-recovery owner, but no failure is measured. Changing it would be a second file outside the inline bound and an addition without an occurrence | `sed -n 1366,1377p tools/outcome_measurement_recovery.py` |

## Additive recommendations found and dropped

- Tightening the owner instruction with "no Markdown fence" (brief Q2, option b). Dropped: it is an addition, it breaks `collect` for retained contexts (see Priced and kept), and the reader fix alone makes the measured reply admissible.
- A shared "model JSON reply" helper across readers (brief Q1). Dropped: no such helper exists to reuse. `wave_driver._workflow_final_reply` and `_workflow_final_text` only select the final row and text. `delegated_routing` and `wave_driver` parse `CODEX-EXIT` header lines, not JSON. `codex_native.final_message` returns text. The only JSON-reply readers are `_returned_result` and `outcome_measurement_recovery._json`, and both are bare. The fix reuses the predicate of the existing CommonMark one-fence reader instead of adding a regex.

## Brief questions answered

1. **The reply.** The final assistant row (`stop_reason: end_turn`, one `text` block) is exactly one fence: ```` ```json ```` on its first line, ```` ``` ```` on its last, 41 lines, no trailing newline and no text outside. The fence content parses to `{schema, state, assessment, business_criteria, global_gates, costs, operator_gate}` with `state: blocked`. The prompt says "Return only JSON with schema='review-cycle-terminal-result-v1' …" and later "Return an additional operator_gate object …". It never mentions fences. No toolkit reader of a model's JSON reply tolerates a fence, and no shared helper exists (see the dropped additions). The existing grammar the fix reuses is `implementation_authorship.payload`'s `len(tokens) != 1 or tokens[0].type != "fence" or tokens[0].info != "json"`.
2. **Minimal fix and safety bound.** Accept exactly one `json` fence that is the whole reply (CommonMark tokens equal one `fence` token with info `json`), and refuse everything else as before. The instruction stays untouched because of the byte-identity re-derivation. Bound, from the new test's subtests, all refused with the quoted `non-JSON` message: prose before the fence, prose after it, two fences, a `python` info string, a bare fence, and a `json` fence holding a prose refusal. A fence with no closing marker reaches `json.loads` with its content. Its only admissible case is a complete JSON object, which then meets the full schema check, so a truncated reply still refuses. The new test reproduces the consumer's path: the launch times out, then `collect` runs with the fenced reply. It fails without the fix (run 1, raised from `collect` → `_claude_native_result` → `_returned_result`) and passes with it (run 2), including an idempotent second `collect` and an unchanged `calls.json`.
3. **Consumer recovery.** See "What the consumer can do now".
4. **Inline fit and mandatory path.** See below. The CLAUDE.md one-liner, with its trailing `[0]` dropped so an empty result prints, returns `[]` for both `tools/terminal_owner.py` and `tests/test_terminal_owner.py`. Neither is on a mandatory path, so no context-budget re-record is owed. No `SKILL.md` or reference is edited.

## Inline-repair fit

It fits. `git diff --numstat` gives `3 0 tools/terminal_owner.py` and `44 0 tests/test_terminal_owner.py`. That is one changed file within 3 added and 0 removed lines, named in the finding's row, plus one test file that only adds lines. Neither is a lifecycle artifact or a dependency manifest. The `Read how` is a backticked executable command whose reading moves from `exit 1` to `review-cycle-terminal-result-v1 blocked` / `exit 0`. Admission is by G-64 into the running version, through `add-to-cycle`. Placement rule: not between a wave's prepare and close, and not inside a protected owner's run.

Regression evidence (`test.log`). Run 1 uses stock `tools/terminal_owner.py` at `4c9dc52a` with the new test added. `test_claude_result_in_one_json_fence_is_collected_and_no_other_wrapping_is` exits 1 with `FAILED (errors=1)`, raised from `collect` with the consumer's own message. Run 2, with `fix.patch` applied, passes that test and 7 neighbours, each run alone with exit 0. The Claude neighbours are `test_claude_protocol_refusal_preserves_reason_without_terminal_publication`, `test_claude_nested_assessment_reports_actual_shape_and_cannot_publish`, `test_claude_timeout_collects_same_session_without_a_second_launch`, `test_claude_public_cli_result_gate_commit_handoff_and_idempotent_collect` and `test_claude_native_replay_substitution_and_extra_permissions_refuse`. The Codex path's `_native_result` is covered by `test_actual_public_native_launch_collect_commit_and_resume_bound` and `test_native_recovery_and_substituted_dispatch_refusals`. The prose-assertion sweep `tests.test_lightweight_contract.ProseAssertionSubjectTests` passes (10 tests). `ruff format --check`, `ruff check` and `mypy tools/terminal_owner.py` are clean.

## What the consumer can do now

Recovery is proven read-only on copies. `scratch/probe/recovery_proof.py` imports the patched toolkit and parses the copied `terminal-k1` files. It touches the consumer worktree only through the toolkit's own replay, under `GIT_OPTIONAL_LOCKS=0`, and the worktree index mtime and size were unchanged before and after. Every check `collect` makes on this session passes:
- the patched `_returned_result` accepts the reply;
- `_validate_bootstrap` passes on the copied transcript;
- `validate_context` passes at the consumer's HEAD (instruction, source inventory, bootstrap commands, read-source grant);
- the machine phase is `blocked`, equal to the result's state;
- the `committed-operator-decision-v1` adjudication is valid, with `evidence_sha256` re-derived;
- 13 criterion rows and 3 gate rows are read, and the gates agree with the phase machine;
- the costs object has four non-empty strings;
- the native pair equals the launched pair and the floor allows it;
- the owner differs from the orchestrator;
- the dispatch binding re-derives its instruction, envelope and source paths;
- the live native session file is byte-identical to the retained record. Its SHA-256 is `cd3e1255f3233879c09f7abe1b33b6781301a0777315b730da379bea4409a595`.

Steps not exercised on the real context: `produce_record`, the ledger render, the staged gate and the commit. These run after the result is accepted, and the fixture test exercises them.

Once the fix is integrated into the toolkit at `/Users/botmateusz/workspaces/claude/claude-skills`, the consumer runs one command, with no relaunch:

```text
cd /Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102 && python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/round_close.py terminal --context /Users/botmateusz/workspaces/szallas-apps-master/figma-parity-captures/mweb-c1/terminal-k1/context.json --collect
```

It writes, stages, gates and commits `docs/impl-guides/review-cycle-delivery-20261112-1000-ledger-20261113-1759.md`, using `terminal-msg.txt` as the message, then prints the result JSON and the Goal handoff line. `collect` uses no wall clock: the model evidence is judged at its recorded `issued_at`. But it re-validates the following, and the consumer must keep each unchanged until it runs:

- **The worktree.** HEAD stays `97e58c9db656b51a6b2fb2d43016401b04da9533` and the tree stays clean (status measured empty). `collect` admits only the ledger path itself as a later change.
- **The native session.** `~/.claude/projects/-Users-botmateusz-workspaces-szallas-apps-master-worktrees-nop-figma-parity-20261102/431847e4-194d-4791-a894-5a03d888244d.jsonl` must stay byte-identical to `terminal-native.json`. Do not `claude --resume` that session. Do not let Claude Code's transcript cleanup age it out: `cleanupPeriodDays` is not set in `~/.claude/settings.json`, so the default period applies.
- **The retained files.** Every file in `terminal-k1/` stays unchanged: `context.json`, `context.prompt.txt` (its digest is bound), `context.binding.json`, `context.log.jsonl`, `terminal-calls.json`, `terminal-native.json` and `terminal-msg.txt`. So do the `collected` wave files under `wave-driver/` that `context.json` names.
- **The toolkit text.** The toolkit's `instruction()`, `BOOTSTRAP_GUIDANCE`, the bootstrap command rendering and the read-source grammar must stay byte-identical. Collect before taking any later release that edits them. 16.12.12 (v81) touches none of them, and the replay above ran on `4c9dc52a` with the fix.
- **The git binary.** `/Library/Developer/CommandLineTools/usr/bin/git` stays present, because the bootstrap commands are re-rendered with it.

## Open operator questions

1. Should a bare ```` ``` ```` fence (no `json` info string) also be accepted? The prototype refuses it to keep `implementation_authorship.payload`'s exact predicate, and no bare-fence reply is measured.
2. Should the same one-fence reading go into `outcome_measurement_recovery`'s Codex `last_agent_message` read? It is the same latent class, but no failure is measured. It would be a full-route card, because it is a second file outside the inline bound.
3. The `Read how` reads the consumer's retained `terminal-k1/context.log.jsonl`. Should that directory be kept until the closing outcome reads CR-01? It is also required for the consumer's own `--collect`.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `4c9dc52ab57e34dac388586cef300a63ee6f8b06`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v82.md low`
