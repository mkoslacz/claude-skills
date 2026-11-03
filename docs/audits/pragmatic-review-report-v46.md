# Pragmatic Review — v46

## Review moment
- **Date:** 2026-11-03 11:18:03
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** c6216e0a5da899d9b72685e34d7cced861236c38 — docs: pragmatic review v45 — two consumer refusals name their real remedy
- **Scope:** `tools/evidence_retention.py` (`classify`, `_checkout_info`, `sweep`, `close`) and `session-wrap-up/SKILL.md` `### Work root sweep`. Limited to three follow-up defects (D7 to D9) that the session "Sweep szallas+asystent" reported on 16.11.1 on 2026-11-03, after it removed by hand 19 checkouts (2.31 GB) the sweep had kept, with manifests in each root's `removal-20261103T*.json`. Judged against `docs/audits/pragmatic-review-report-v44.md` `## Priced and kept`, which already kept D3's hold
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.11.1

## Summary

Two of the three proposals already exist in the code. `_checkout_info` calls a checkout `regenerable` only when it is clean, its worktree is registered and unlocked, and every commit not already at a source tip is contained in a source ref. That is the git-state test D7 asks for. `classify` reads citations per checkout path, so inside a closed run an uncited regenerable checkout is prunable even when the run is cited. That is D9's "protect only the cited files". What holds the 21 GB is the closed marker. The operator route for a cycle that never reaches `cycle_complete` was decided in 16.7.0: "A cycle that ends `BLOCKED` or by an operator decision is closed by root 2's hand-written line" (`docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md` C-01). No tool output and no runbook names that line. Twice on 2026-11-03 an operator went around the tool instead: this repository's c17 was closed by an in-process `_mark_closed` call, and the szallas host's 19 checkouts were deleted by hand. The honest change is one refusal text.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 5 | 💡 low | `tools/evidence_retention.py` `close`, the refusal `resume record does not report cycle_complete true` | Two tool bypasses on 2026-11-03. c17 here needed `_mark_closed` called in-process before `prune` freed 2.69 GB. On the szallas host, 19 checkouts (2.31 GB) were deleted by hand on the operator's instruction, outside this tool, which `CLAUDE.md` names as the way to delete evidence ("use it instead of deleting an evidence root by hand"). In the szallas dry run 39 of 54 runs are `not-closed`. The refusal names no route, while the route the operator owns was decided in 16.7.0 | Nothing. The `cycle_complete` gate stays: marking every ending "would let root 2 prune the evidence that a resumed gate, bound or stall still needs" (C-01). Only the text gains the decided operator route | `4313a9ac` ([IMPL-12], 2026-10-23) wrote the refusal. Its source's C-01 (resolved) and A-04 both say the operator writes the line by hand for a `BLOCKED`, operator-ended or legacy run. Searched `git log -S'cycle_complete' -- tools/evidence_retention.py` and `grep -rl 'Evidence status: closed' references session-wrap-up review-cycle toolkit-help`, which matched no runbook (only `CLAUDE.md`'s 16.7.0 line) | End the refusal `…; a cycle that ended BLOCKED, by an operator decision or before 16.7.0 is closed by the operator appending the line "Evidence status: closed" to the run's STATE.md (operator-findings-20261023-2127 C-01)`. No new option, no change to the gate |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v46.md#CR-01` | `close` with a resume record whose `cycle_complete` is not `true` refuses, changes nothing, and names the hand-written `Evidence status: closed` line | From the repository root: `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_close_without_a_complete_cycle_names_the_operator_close_line`. The observable is the exit status of a test the card writes over the real CLI | `FAILED (errors=1)` at `c6216e0a5da899d9b72685e34d7cced861236c38`; the test is absent |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The closed-state requirement for pruning a checkout inside a run (`can_prune_inside` needs `state is True`, D7) | Most of the ~21 GB on the szallas host: 39 of 54 runs `not-closed`, and only 2.31 GB met the reporter's own stricter test | A writer worktree that `prepare` has just provisioned is clean and at its base, which a source ref contains, so unless it is locked it reads `regenerable`. Between turns no process holds it open, so `open-handle` does not see it. Git state plus liveness would therefore remove a live wave's worktree before its capture. The reporter needed two signals the tool does not have to stay safe, 48 h of transcripts and 24 h of mtimes. G-70 rejects any age threshold ("elapsed time never makes a run prunable") | `docs/audits/operator-decisions-20261023-1935-evidence-retention-rules.md` G-70; `tools/evidence_retention.py` `_checkout_info`, `classify` |
| Attribution only from `launch-input.json` `root` (D8) | 24 of 54 runs `unattributed` under `sweep` | Deriving it from checkouts would not free those runs, because they are also `not-closed`. Once a run is closed, `prune --root <dir>` reaches it with no attribution, and a multi-source run as well. v44 kept this hold for the same reason | `docs/audits/pragmatic-review-report-v44.md` `## Priced and kept` |
| Citations pinning a cited checkout path (D9) | 44 of 54 runs `cited`; 261 asystent-2 citations of one run | Citations are already read per checkout path. A cited run's uncited regenerable checkouts are prunable once the run is closed. Keeping a cited checkout is the rule that keeps "a frozen repro clone an active cycle names" (G-71) | G-71; `tools/evidence_retention.py` `classify` (`_has_citation`, `can_prune_inside`) |

## Additive recommendations found and dropped

- Pruning by git state plus session liveness, transcript scans or mtimes (D7): a new liveness reader, and the age threshold G-70 rejected. Kept above.
- Deriving a run's repository from its checkouts' `commondir`/`origin`, or sweeping several repositories at once (D8): new attribution machinery that frees nothing while the run is not closed.
- Committing durable evidence into the consumer repository, recording its sha256, or citing checkouts by commit SHA (D9 a, b): a new evidence contract for consumer reports. That the dangling asystent-2 citations of a removed directory hold nothing is already the case.
- A sentence in `session-wrap-up/SKILL.md` about the hand-written line: a mandatory-path addition. CR-01 puts it where the operator meets the refusal.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `c6216e0a5da899d9b72685e34d7cced861236c38`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v46.md low`
