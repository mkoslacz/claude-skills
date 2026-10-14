# Operator findings — transcript retain

**Generated:** 2026-10-14 14:05
**Source:** the Litoralul cycle's wave 3 close refusal of 2026-10-14, reported by that consumer session, repaired under Mateusz's standing instruction to fix what blocks delivery without a further question; measured on the consumer's transcript and the code at the emission head.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`; emission head `c35ad0b8f843bdccd42f6f1f0d4d1e95ee7f59b9` (16.1.1 verified)

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | `wave_driver.py retain` (and `close-round`'s retain step) admits a completed Workflow transcript whose final assistant reply is followed only by harness attachment rows. | E-01–E-04 | OP-01 |
| B-02 | Delivery terms: a separate delivery right after 16.1.1, released and installed as 16.1.2 after a clean verification; one standalone guide; one native Claude writer at the `standard` tier; one protected verification. | E-01 | Binding constraint, not a finding |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Mateusz's instructions of 2026-10-13 in this session; the consumer session's report of 2026-10-14 | Mateusz: "jeśli weryfikator zdegraduje któreś karty to nie ma co pytac tylko naprawiaj" and "bez efektu produkcyjnego nie ma zmiany". The Litoralul API review-cycle-2 session, working for him, reported its wave 3 `close-round` refused at retain and asked for this repair rather than a workaround. | observed | B-01, B-02 |
| E-02 | measurement | `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/transcript-retain-20261014/consumer-transcript-tail.json`, extracted from the consumer's wave 3 integrator stage transcript (`wf_a542502f-005`, agent `ac4810a571dbf17a7`, Claude Code 2.1.283) | Its last three rows: an assistant row with a thinking block and no stop reason; an assistant row with `stop_reason` `end_turn` and a text block (the full integrator return); then an `attachment` row of type `prompt_snapshot`, 24 ms later. The refusal: `WAVE_DRIVER_RETAIN: Agent 5/integrator needs exactly one completed transcript for brief a092f3e1…; found 0`. This session's own Workflow transcripts on the same CLI version still end with the assistant row, so the attachment is new harness output that reaches sessions independently. | observed | B-01 |
| E-03 | code | `tools/wave_driver.py` `_workflow_transcript_complete` and `retain_workflow_records`; `tools/tier_honouring.py` stage comparison | The predicate requires the last row to be an assistant message with a text block and no `tool_use` stop, so a completed transcript followed by an attachment row counts as incomplete and retain refuses the whole run. It is the only last-row predicate on Claude transcripts (`tools/codex_native.py` and `tools/terminal_owner.py` read Codex events). Honouring refuses `STAGE_RECORD_MISSING` for a stage that ran without its kept record, so a skipped retain also defers honouring. | observed | B-01 |
| E-04 | measurement | OP-01's `Read how`, run from the repository root at the emission head | `False True False` | observed | Expected effects |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | — | No evidence conflicts with the repair. | — | resolved |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | Harness attachment rows after the final assistant reply carry no conversation turn, so a transcript ending that way is as complete as one ending at the reply; a user row after the reply still means the run continued. | E-02 | The consumer's wave 3 retain after the install, and the predicate's reading. | yes | open — judged by the delivery's verification and that retain |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | This worktree and branch at the emission head. | not-triggered |
| G-ACCEPTANCE | E-04 | The finding names its reading; this delivery's protected verification is the acceptance. | not-triggered |
| G-REFERENCE | E-01 | No reference artifact defines the outcome; `direct-change`. | not-triggered |
| G-INJECTION | E-02 | The transcript is read as data; only row types, stop reasons and block types are extracted. | not-triggered |
| G-CONFLICT | C-01 | No conflict. | not-triggered |
| G-EVIDENCE | E-02–E-04 | Every conclusion rests on the extracted rows, the code and an executed reading. | not-triggered |
| G-WEB | — | `skip`: no external fact is needed. | not-triggered |
| G-DECISION | E-01 | A defect repair under the operator's standing instruction; he can stop it. | not-triggered |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | Transcript retain | `_workflow_transcript_complete` reads only a transcript's last row (E-03), and the harness now appends an `attachment` row of type `prompt_snapshot` after a Workflow agent's final reply (E-02), so retain refuses a completed transcript and with it the whole wave close. Impact: every wave close whose transcripts end that way stops at retain, and its honouring can only run after retain; the consumer's wave 3 is stopped there now. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261014-1405-transcript-retain.md#OP-01` | What `wave_driver._workflow_transcript_complete` returns for a final assistant reply followed by a `prompt_snapshot` attachment row, for the reply alone, and for the reply followed by a user row: the predicate retain applies to every Workflow transcript | From the repository root: `python3 -c "import sys;sys.path.insert(0,'.');from tools.wave_driver import _workflow_transcript_complete as f;a={'type':'assistant','message':{'stop_reason':'end_turn','content':[{'type':'text','text':'done'}]}};s={'type':'attachment','attachment':{'type':'prompt_snapshot'}};u={'type':'user','message':{'content':'more'}};print(f([a,s]), f([a]), f([a,u]))"` | At emission head `c35ad0b8`: `False True False` |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | The predicate skips trailing rows whose type is neither `assistant` nor `user` before applying its existing check; a trailing user row still makes the transcript incomplete. | OP-01's reading prints `True True False`; a retain over a run whose transcript ends with a `prompt_snapshot` row keeps it. | E-02, E-03, A-01 | The brief-digest binding, the attempt rule, Codex event readers. |

## Handoff
- Source: `consumer report of 2026-10-14: wave 3 close refused at retain`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `c35ad0b8f843bdccd42f6f1f0d4d1e95ee7f59b9`; E-04 reading
- Next: `/impl-guide docs/audits/operator-findings-20261014-1405-transcript-retain.md low`
