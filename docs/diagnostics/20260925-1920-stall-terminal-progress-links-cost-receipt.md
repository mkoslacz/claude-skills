# Toolkit repair: stall terminal, progress links, native CLI start bound, review cost receipt

2026-09-25. Diagnosis baseline `16e359cc0bb97ed8c02ab87096d024f102ccd9bb` on
`codex/round12-toolkit-repairs`; repaired on branch `fix/terminal-stall-progress-cost-receipt` in an
isolated worktree. The Asystent and DIX runs that exposed these defects ran on `e1e829a`, before
`16e359c`; they are evidence of the defects, not of a regression introduced by `16e359c`. Both
repositories were read only, through scratch clones: no guide, ledger, report or code of theirs was
changed. This is an ordinary repair record, not a lifecycle closure. Not activated: no push, no
install, no symlink change, no version bump.

## 1. A legal STALL could not reach the protected terminal

**Cause (established).** `round_close.resume_machine` replays the ledger through
`record_iteration`. When that returns a `BlockedHandover` (two consecutive observations with an
empty global `left(n)`), the replay raised it as `RoundCloseError("resume: " + handover.render())`.
`terminal_owner._subject` reconstructs through the same function, so a cycle that ended on its own
executable terminator could never be attested. Reproduced on the Asystent clone (`e5e7ab9`):

```text
round close blocked: resume: state: BLOCKED
stop_reason: stall
```

**Repair.** The replay keeps the returned stop: the machine stays `BLOCKED` with its real reason,
and anything after it in the history refuses by name (`… follows the terminal stall stop; history
after a stop is contradictory`): a later observation, a completed delivery round, a target-IV
replan, or a committed implementation report fed by the stopped head. The summary carries
`stop_reason`, `next_attempt: null` and the handover's own `next_action`; the budget is read, never
reset. `_subject` attests a replayed stop as it is — never re-derived as BOUND or SUCCESS, even
with the budget spent — and refuses closing outcomes for it. `repair-preflight` names the stop
(`STALL`) instead of `BOUND` or a raw `TransitionViolation`. The mint, the ledger, the gate and the
handoff are the existing protocol; the attestation's stop reason is `stall`.

**Evidence.** Public `resume` on the Asystent clone now reads `phase blocked`, `stop_reason stall`,
20 of 20, `next_attempt null`, `next_action "STALL: operator must re-scope or end the work; no
further attempt is admitted"`. `_subject` on the same clone reaches the owner boundary with the
stall handover (8 unresolved refs, both guides bound, 23 source files), and a further
`begin_implementation_attempt` refuses. No live owner was launched.
`TerminalOwnerStallTests` drive `round_close.py terminal` through the account-free transports
(`claude` CLI fixture and fake Codex server): stall with budget left, stall with budget spent,
plain BOUND, closing outcomes refused, an observation / a corrupted digest / an attempt after the
stall refused before any launch, and `repair-preflight`. A fixture transport proves the driver's
reconstruction and publication only, never a real attestation.

## 2. `progress` chose reports by file-name prefix

**Cause (established).** `render_progress` listed a guide's reports by the guide's and the First
guide's file-name stems. The target-IV replan's verification reports are named
`i1-alpha-recovery-iv-verify-report-*`, so for
`i1-alpha-recovery-iv-impl-guide-20260924-1144.md` the chain head was the old `…-20260924-1115`
report, rounds 18–20 read `running`, and every card read `awaiting verification`.

**Repair.** A guide is a tracked file carrying a `### IMPL-nn:` card heading (the skill's own
guide rule); a report is a file with `## Card results` or `## Card verification` (its last name
role only where it has neither), read with fenced samples and comments blanked. A report joins the
guide its own `**Source:**` (else Handoff `- Source:`) tuple names first, by identity, not name. A
guide whose `**Source:**` is exactly one tracked verification report continues that report's
guide, followed both ways, so every guide of one chain reads one head and one set of rounds; an
earlier guide contributes only the reports up to its replan source. Reports declaring another Goal
package are not the chain's. A fork, a cycle, a replan source that is missing or links nowhere, a
verification that starts a guide outside the chain, a report naming a chain guide under another
package, or a report named after a chain guide that names no source at all makes the chain head —
and with it the round rows, `Rounds detail` and the budget fields — `unavailable — {reason}`, never
the newest file or a count of the survivors. No registry, no renaming.

**Evidence.** Asystent, both guides of the chain: head
`…i1-alpha-recovery-iv-verify-report-20260925-1631.md`, rounds 12–20 done, 9 of 9, 20 of 20,
`next_attempt null`, card outcomes `partial 2, verified 6`, ELI5 `no round is running`. A sweep of
every guide in the Asystent, DIX and toolkit repositories raised no error; the differences were
read one by one (legacy forked chains now read `unavailable`, several stale or wrong heads —
a guide file, an implementation report, a foreign newer report — are gone).

## 3. The native CLI smoke's 10 s timeout

**Cause (established).** The first exec of a newly written `claude` binary waits for macOS's
first-launch security scan. The npm installation was rewritten with the same version every 30
minutes. Of 29 retained scans of the installed path (median 3.05 s, max 11.92 s), the two above
10 s coincide exactly with the two retained gate failures (10.45 s and 11.92 s), which ran at load
21–35 and used almost no CPU. Under this repair's own review load (~300–320) the unchanged test
failed with `TimeoutExpired` at 10.36 s on a freshly written copy; with the repair the same test
passed in 31.9 s on a fresh copy and in 10.7 s on an already scanned one. That run does not
separate the scan from the load — at that load a scanned binary also exceeded 10 s — so it shows
the bound's margin, while the gate failures' cause rests on the log correlation. Hypotheses, not
measured: which session's auto-updater reinstalls every 30 minutes, and the scan's priority.

**Repair.** One start bound, `terminal_owner.CLAUDE_START_BOUND_SECONDS = 60`, derived from those
measurements, is used by the smoke and by the production `--version` check (which had the same
10 s exposure). The smoke still runs the production argv and asserts exit 1, empty stdout and the
exact empty-input refusal; a hang still fails; nothing is retried or skipped.

## 4. Extended code review had no runtime cost receipt

**Cause (established).** No skill told an author how to embed `runtime-cost-receipt-v1`, the ECR
template had no cost field, and draft preflight passed a report without a receipt, so
`durable_projection.py` refused DIX v7 (`authoritative artifact must contain exactly one embedded
runtime-cost-receipt-v1`). A malformed receipt fence also produced that same "missing" message.
With a valid receipt the projection would still have misread an ECR report: bare Scope IDs counted
0 targets and `❌ crit.` rows fell to `low`.

**Repair.** `round_close.py cost-receipt` embeds the code-owned receipt into an authored draft
before its one `## Handoff` line, through the existing producer and digest binding; it refuses a
draft with a second raw `## Handoff` (the projection reads the first raw one, so a quoted template
would be projected) and a draft with CR line endings (the fence reader is LF-only). `preflight
--require-cost-receipt` refuses a draft without a receipt, checks the receipt's commit is HEAD or
its ancestor, and reads the bytes to be committed. A fence naming the receipt schema that is not
canonical JSON is now "malformed", never "missing". The projection resolves bare and grouped Scope
IDs and takes severity from a severity cell (`crit.`/`med.` included) before prose. ECR's output
procedure embeds and validates the receipt before saving when its reply will be the compact
projection; the receipt covers every attempt, and an unmeasured attempt or local value means no
receipt, the gap named in **Cost vector**, and the full report. The DIX v7 report and its audit
were not touched or repeated.

## Independent review

Two review rounds. First, four lens reviewers (stall, progress, cost, test falsifiability with 58
mutants) and two skeptics per finding reviewed the first candidate; then two reviewers and one
skeptic per finding reviewed the revised one (whole-corpus progress sweep, 43 + 26 mutants). The
second round's upheld findings made guide and report roles content-based, blanked fenced samples,
kept unbackticked tuple positions, made the round rows unavailable with the head, and stopped a
prose mention of the receipt schema from blocking binding. The first round's upheld findings led
to the grouped Scope form, the previous head read from the link, fragment and `docs/audits`
sources, the cut at the replan source, the unlinked and foreign-report rules and most added tests;
the post-stop attempt refusal and the ancestry and byte checks were added although their findings
were judged pre-existing. A skeptic showed that counting only reader-visible Handoffs
would let the projection read a quoted template's Handoff, so binding keeps raw counting.

## Not checked

No live protected owner, no real model call, no Asystent or DIX product sweep, no re-audit. A CRLF
report cannot carry a projectable receipt (the fence reader is LF-only); binding refuses it.
