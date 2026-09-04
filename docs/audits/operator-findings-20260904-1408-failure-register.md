*plumbrule v12.0.1*

# Operator findings — the loop's iteration ledger records the open set and never the failures observed reaching it

**Generated:** 2026-09-04 14:08:50 CEST
**Toolkit version:** 12.0.1
**Source:** operator observation on 2026-09-04, made while reading how two prior findings compose, that the review loop needs a failure register beside its timing register
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

Two findings already cover the halves. `…-1133-retrospective-blind-spots.md#OP-01` persists each
timed command's duration beside a contention indicator and names `tests-review` and
`session-learnings` as its consumers. `…-1133#OP-02` gives a retrospective lens that classifies each
observed guard failure into a named class. `…-0840-continuous-mode.md#OP-02`'s durable-state
requirement names three files: the ledger, the decision register and the per-lifecycle stage table.

The gap is between them, and `review-cycle/SKILL.md` shows it exactly. That skill already writes a
loop-time register — the iteration ledger, one row per open-set observation, accumulated in memory
and written to `docs/impl-guides/{stem}-ledger-YYYYMMDD-HHMM.md`. So the mechanism is present and
proven. What the ledger records is **where the work stood**. What nothing records is **what went
wrong getting there**, so the lens is asked at the end of a run to classify what nobody wrote down.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | `review-cycle/SKILL.md`'s iteration ledger, against `…-1133#OP-02`'s retrospective lens | **The loop's durable state records the open set, the decisions and the stage table, so a guard failure observed in hour three is gone by the retrospective in hour twenty unless a human wrote it down by hand.** Measured over 81 tracked skills and references — the contract files, since a report describing a gap is not the contract that closes it — **0** require a failure to be recorded when it is observed, while the iteration ledger is contracted and is a loop-time register of exactly the needed shape, so this is an unapplied mechanism rather than a missing one. The cost is measured, not projected, and is why this finding exists: an unattended run of roughly twenty hours produced **twelve** guard failures, and every one survived only because the driver hand-wrote three notes into a scratch directory outside the repository. The analysis that classified them into three classes, returned `do not build it` for the obvious census, and produced the small design that was actually built was fed **by those three notes**; without them it would have received eight remembered instances instead of twelve measured ones. Reconstructing them afterwards from the run's own transcripts is not a fallback — that run left twenty-odd workflow transcripts of 300 to 700 KB each, and the failures in question are silences, which is what makes them invisible to a search that does not already know what to look for. Outcome: the iteration ledger gains a sibling failure register, appended at the moment a failure is observed and carrying what the lens needs to classify it — the guard, the property it was meant to hold, the reading that showed it silent, and the artifact or commit it was observed against — and `…-1133#OP-02`'s lens reads that register instead of reconstructing from transcripts. |

## Expected effects

The reading is a proxy over normative vocabulary and declares it. Its negative control is the
iteration ledger: a loop-time register the contract already carries, which the control half must
find and the counted half must **not** count — without it a zero cannot be told apart from a
mis-rooted scan. The scan covers contract files only, so this report's own text cannot satisfy the
requirement it describes.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260904-1408-failure-register.md#OP-01` | how many tracked skills or references require a guard failure to be recorded at the moment it is observed | `python3 -c "import pathlib,re;ps=sorted(list(pathlib.Path('.').glob('*/SKILL.md'))+list(pathlib.Path('references').glob('*.md')));g=lambda p:p.read_text(encoding='utf-8',errors='ignore');atobs=[str(p) for p in ps if re.search(r'failure register',g(p),re.I) or re.search(r'record[^.]{0,80}failure[^.]{0,80}(when|as)[^.]{0,40}observ',g(p),re.I)];ctl=[str(p) for p in ps if re.search(r'iteration ledger',g(p),re.I)];print({'contract_files_requiring_a_failure_record_at_observation':len(atobs),'control_iteration_ledger_is_contracted':len(ctl)>0,'contract_files_scanned':len(ps)})"` — run from the repository root. proxy: the failure-register and record-at-observation vocabulary stands for "requires the record"; negative control: the already-contracted iteration ledger in `review-cycle/SKILL.md`, a loop-time register of the same shape which must raise `control_iteration_ledger_is_contracted` while never being counted as a failure record → `True` beside a zero | `{'contract_files_requiring_a_failure_record_at_observation': 0, 'control_iteration_ledger_is_contracted': True, 'contract_files_scanned': 81}` |

## Handoff
- Source: `operator observation, 2026-09-04`; the twelve instances recorded by hand in `~/claude-evidence/round2-loop/{INSTANCE-NINE.md,MENTION-COUNTING-OBSERVABLES.md,CARD-A-REGRESSION.md}`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `698cf616952d7de78cc10d3c3f0a13f8652dadfc`. The reading re-run at that commit returns the recorded value and the control passes. **This reading was wrong once and the mistake is instructive:** its first scope included this week's source reports, so the report carrying the finding satisfied the requirement it described and the re-run returned `1` against a recorded `0`. Scoping to contract files fixes it on the merits — a report is not a contract — but the defect was caught only by re-running the command out of the finished file, which is the practice this session repeatedly needed. **Why this is not a duplicate of `…-1133#OP-02`:** that finding asks for a lens that classifies; this one asks for the record the lens reads. A lens with no register classifies whatever the driver happened to write down, which this session measured as the difference between twelve instances and eight. **What must not be built:** not a second ledger, not a registry of rules, not a count. The adversary of this session's own guard analysis returned `do not build it` for a census over normative prose and that verdict stands — this register holds failures **actually observed**, one entry per observation, and is empty on a clean run. **What must not be over-corrected:** an append-only register invites logging everything. Its entries are guard failures — a check that passed while the property it names did not hold — never ordinary test failures, which the suite already reports.
- Next: `/impl-guide docs/audits/operator-findings-20260904-1408-failure-register.md medium`
