# R6-protected-record — repair round 1

Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
Verification consumed: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`
Base / delivery commit: `51ef0356816d40529305eb813971adf33ca52c94` (proved with `git cat-file -e`)
Worktree: `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_9c42ab6d-952-6`
Host: darwin 24.6.0. Python: the ambient interpreter (`PYTHONPATH` left intact per the round's environment rule).

---

## IMPL-30 — Prove the protected-admission producer against real native records

### The bullet that was unmet

DoD 3, and only DoD 3. The verification report (`### IMPL-30`, `#### DoD checklist` item 3) recorded:

> **The implementation report records both producer runs' exit statuses and stderr verbatim, plus
> one cross-runtime `--writer-native` run** — **NOT MET.**
> `grep -n "writer-native\|protected_runtime_record.py --runtime\|--native"` over
> `docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md` returns **zero** matches […]
> With it absent, nothing in the delivery distinguishes a real capture from a synthetic one —
> which is the exact failure the card exists to close.

DoD 1, 2, 4 and 5 were measured MET at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and are untouched
by this repair. DoD 6 is sweep-owned.

The card's own `#### Edge cases` closes with: *"whether the committed fixture is genuinely a capture
rather than a hand-written file cannot be asserted by a test; the implementation report's recorded
producer runs against the unredacted originals are the evidence"*. So the repair for this bullet is
the measurement and its verbatim record — **not** a new assertion. Adding one would contradict the
card's explicit not-testable clause and would leave the bullet itself still unmet.

### What I changed

**No repository file was changed, and none should be.** DoD 3 is a report-content bullet: what it
asks for is a producer run against the *unredacted originals* and a verbatim record of its exit
status and stderr. `tools/protected_runtime_record.py` refused nothing (card step 4: "Repair any
shape still refused" — nothing was refused), and card step 5's blocked-measurement escape does not
apply because **both** real records are present on this host. `git status --porcelain` is empty and
HEAD is the base commit `51ef0356816d40529305eb813971adf33ca52c94`.

DoD 4 therefore holds trivially and structurally: `git log --oneline -1 --
tools/protected_runtime_record.py` is `7f50b11` (a prior round), and `git log --oneline
16aa807..HEAD -- tools/protected_runtime_record.py` returns **0** commits — the producer is
byte-identical across the delivery and across this repair, so every `BLOCKED:` coordinate name and
error identifier is unchanged.

### The unredacted originals located on this host

| Runtime | Path | Bytes | Records | SHA-256 |
|---|---|---|---|---|
| Claude sub-agent transcript | `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/06484282-62cb-47cc-91ef-23d807bb2592/subagents/workflows/wf_2ac625d3-afa/agent-a866eb2d5045ef0b9.jsonl` | 77,722 | 14 | `ad165f985c3b0ea2cd66bf3b2cd2c79347122960363e3e117db9d180a0072732` |
| Codex rollout | `/Users/botmateusz/.codex/sessions/2026/09/02/rollout-2026-09-02T12-23-02-01a061a4-bf96-7a21-a18e-71619100210a.jsonl` | 783,686 | 81 | `1960cf2750e1f9b44b11b4b281c459fddfbe1528343e9897842a28dec273fef4` |

Both were opened read-only. Neither was modified: the two digests above were taken **before** the
runs and re-taken **after** every mutation below, and are identical (see "Restore proof").

The Claude original's own identities are the fixture's constants: `agentId a866eb2d5045ef0b9`,
`sessionId 06484282-62cb-47cc-91ef-23d807bb2592` — and the parent session id is a *directory
component* of the original's path, which is how the sub-agent file was found.

### Producer runs against the unredacted originals — exit statuses and stderr, verbatim

All three run from the worktree root at `51ef0356816d40529305eb813971adf33ca52c94`. `$CL` and `$CX`
are the two paths in the table above. The admitted-state files were generated into the session
scratchpad with `expected_base` / `final_head` = `51ef0356816d40529305eb813971adf33ca52c94`,
`verifier_resolved_effort` = `xhigh`, `execution_owner` = `execution:worker`, `verdict_owner` =
`verdict:verifier`.

**Run 1 — Claude verifier, own writer**

```
$ python3 tools/protected_runtime_record.py --runtime claude --native "$CL" --state state-claude.json
exit=0
stderr (0 bytes):
stdout:
{"admission_started_at":"2026-08-17T20:50:21.100Z","admitted_writer_rows":[{"final_head":"51ef0356816d40529305eb813971adf33ca52c94","joined_at":"2026-08-17T20:50:18.367Z","owner":"a866eb2d5045ef0b9","terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-sonnet-5","admitted_writer_owners":["a866eb2d5045ef0b9"],"execution_owner":"execution:worker","expected_base":"51ef0356816d40529305eb813971adf33ca52c94","issued_at":"2026-08-17T20:50:21.100Z","no_history_run_id":"a866eb2d5045ef0b9","verdict_owner":"verdict:verifier"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-sonnet-5"}
```

**Run 2 — Codex verifier, own writer**

```
$ python3 tools/protected_runtime_record.py --runtime codex --native "$CX" --state state-codex.json
exit=0
stderr (0 bytes):
stdout:
{"admission_started_at":"2026-09-02T10:23:04.960Z","admitted_writer_rows":[{"final_head":"51ef0356816d40529305eb813971adf33ca52c94","joined_at":"2026-09-02T10:23:03.302Z","owner":"01a061a4-bf96-7a21-a18e-71619100210a","terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"gpt-5.6-luna","admitted_writer_owners":["01a061a4-bf96-7a21-a18e-71619100210a"],"execution_owner":"execution:worker","expected_base":"51ef0356816d40529305eb813971adf33ca52c94","issued_at":"2026-09-02T10:23:04.960Z","no_history_run_id":"01a061a4-bf96-7a21-a18e-71619100210a","verdict_owner":"verdict:verifier"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"gpt-5.6-luna"}
```

**Run 3 — the cross-runtime `--writer-native` handover (Codex verifier reading a Claude writer)**

```
$ python3 tools/protected_runtime_record.py --runtime codex --native "$CX" \
      --writer-runtime claude --writer-native "$CL" --state state-cross.json
exit=0
stderr (0 bytes):
stdout:
{"admission_started_at":"2026-09-02T10:23:04.960Z","admitted_writer_rows":[{"final_head":"51ef0356816d40529305eb813971adf33ca52c94","joined_at":"2026-08-17T20:50:18.367Z","owner":"a866eb2d5045ef0b9","terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"gpt-5.6-luna","admitted_writer_owners":["a866eb2d5045ef0b9"],"execution_owner":"execution:worker","expected_base":"51ef0356816d40529305eb813971adf33ca52c94","issued_at":"2026-09-02T10:23:04.960Z","no_history_run_id":"01a061a4-bf96-7a21-a18e-71619100210a","verdict_owner":"verdict:verifier"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"gpt-5.6-luna"}
```

The handover record carries the Codex verifier's model and run id and the **Claude** writer's owner
and `joined_at` — the two halves come from two different runtimes' real records.

**Run 4 — independent validation of the record run 3 emitted**

```
$ python3 tools/protected_runtime_record.py --validate out-cross.json
exit=0
stderr (0 bytes):
stdout:
valid
```

### The mutation that should break these readings, and the measured red set

A recorded `exit=0` is worth nothing if the same three lines would be recorded when the producer
never ran. The falsification is the card's own integration scenario: replace a native file with one
missing the coordinate. Both mutations were made on **copies** in the scratchpad; the originals were
never opened for writing.

| # | Byte-exact mutation | Command | Measured result |
|---|---|---|---|
| A | copy of the Codex original with every `"type":"turn_context"` record deleted (3 of 81 records), passed as `--native` | run 3's command with `--native` repointed | **exit=1**, stdout 0 bytes, stderr verbatim: `BLOCKED: Codex native record is missing accepted_model` |
| B | copy of the Claude original with the `agentId` key removed from all 14 records, passed as `--writer-native` | run 3's command with `--writer-native` repointed | **exit=1**, stdout 0 bytes, stderr verbatim: `BLOCKED: Claude native record is missing writer_terminal_evidence` |

2 of 2 reddened. No green control. Both `BLOCKED:` coordinate names are the pre-card identifiers,
consistent with DoD 4.

### Corroboration that the committed fixtures are captures of these originals

This is the claim DoD 3's evidence exists to support, so it is measured rather than asserted. Under
**identical** admitted state, the producer was run a second time against the two committed redacted
fixtures and the emitted canonical records were compared byte for byte with runs 1-3:

```
$ python3 tools/protected_runtime_record.py --runtime claude --native tests/fixtures/protected-runtime-record/claude-subagent-transcript.jsonl --state state-claude.json   # exit=0
$ python3 tools/protected_runtime_record.py --runtime codex  --native tests/fixtures/protected-runtime-record/codex-rollout.jsonl              --state state-codex.json    # exit=0
$ python3 tools/protected_runtime_record.py --runtime codex  --native …/codex-rollout.jsonl --writer-runtime claude --writer-native …/claude-subagent-transcript.jsonl --state state-cross.json   # exit=0

$ cmp out-claude.json fix-claude.json   ->  IDENTICAL
$ cmp out-codex.json  fix-codex.json    ->  IDENTICAL
$ cmp out-cross.json  fix-cross.json    ->  IDENTICAL
```

Structural correspondence, independently:

- Claude: original and fixture are both **14** records with the identical `type` sequence
  `user, attachment, attachment, assistant, assistant, user, assistant, assistant, user, assistant, assistant, user, assistant, assistant`.
- Codex: original 81 records, fixture 12 — the redaction dropped every `response_item` and the one
  `world_state` record (none of which the adapter reads) and kept the `session_meta` head, all
  **3** `turn_context` records and the `event_msg` spine.
- Adapter readings of the **unredacted** originals, which are exactly the fixture constants pinned
  in `CapturedNativeRecordTests`:
  - Claude: `no_history_run_id a866eb2d5045ef0b9`, `accepted_model claude-sonnet-5`,
    `accepted_effort xhigh`, `issued_at 2026-08-17T20:50:21.100Z`,
    writer `{joined_at 2026-08-17T20:50:18.367Z, owner a866eb2d5045ef0b9, terminal_state complete}`.
  - Codex: `no_history_run_id 01a061a4-bf96-7a21-a18e-71619100210a`, `accepted_model gpt-5.6-luna`,
    `accepted_effort xhigh`, `issued_at 2026-09-02T10:23:04.960Z`,
    writer `{joined_at 2026-09-02T10:23:03.302Z, owner 01a061a4-bf96-7a21-a18e-71619100210a, terminal_state complete}`.

The `CapturedNativeRecordTests` docstring sentence "The producer was run end to end against the
unredacted originals in the same session" now has a recorded run behind it.

### Restore proof

- The two originals were never written to. SHA-256 **before** the runs and **after** every mutation:
  `ad165f985c3b0ea2cd66bf3b2cd2c79347122960363e3e117db9d180a0072732` (Claude) and
  `1960cf2750e1f9b44b11b4b281c459fddfbe1528343e9897842a28dec273fef4` (Codex) — identical in both
  readings. Mutations A and B were written as separate scratchpad files, so there was nothing to
  revert.
- `git status --porcelain` is empty at the start and at the end of this repair.
- `git rev-parse HEAD` = `51ef0356816d40529305eb813971adf33ca52c94`, unchanged.

### Checks run (each once)

| Check | Result |
|---|---|
| `python3 -m unittest tests.test_protected_runtime_record` | exit **0**, `Ran 22 tests in 0.083s`, `OK` — includes `test_claude_transcript_yields_agent_id_not_parent_session` and `test_codex_rollout_reads_model_and_effort_from_payload` (DoD 5) |
| `git log --oneline 16aa807..HEAD -- tools/protected_runtime_record.py` | 0 commits (DoD 4) |

Per the round's rules `tools/concurrent_test_run.py` and the coverage floors were not run. No file in
my declared set changed, so no linter input moved and no gate verdict could differ from the base.

### Outcome

DoD 3 is now satisfiable by the implementation report that carries the section above: both producer
runs' exit statuses (`0`, `0`) and stderr (empty, 0 bytes each) are recorded verbatim, plus the
cross-runtime `--writer-native` run (`exit=0`, stderr empty) and its independent `--validate`
(`exit=0`, `valid`). The two falsifying gap runs, with their non-zero exits and named `BLOCKED:`
coordinates, are what make those three zeros a measurement rather than a transcription.

Card status after this repair: **6 of 6 DoD points addressed**, with bullet 6 remaining sweep-owned
as the verification recorded it.
