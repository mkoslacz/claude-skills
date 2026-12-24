# Operator decisions — register entry G-490: the coordinator corrects its own wording of the full-gate topic

**Generated:** 2026-12-23 22:35:22 CET
**Source:** the coordinating session (tmux `plumbrule-review`), which wrote the delivery brief of lane Q. Its log records the correction on 2026-12-23 at 22:30, and lines 21 to 24 of `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/q/delivery-brief.md` hold the corrected wording. The lane Q session (tmux `plumbrule-q`) carried it to the author of this file
**Target:** `OP-03` of `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md`, committed in `66e8c771`

**This is not an answer of the operator.** The operator was not asked about it. It is the coordinating
session's correction of its own mistake, and it returns to what the operator accepted in `G-466`
(`docs/audits/operator-decisions-20261222-2133-source-repair-p1.md`): "the project's full gate with its exit
status or 'not run'", topic 16 of `docs/specs/source-repair-program-20261222-2140.md`.

## Decisions

| Decision | Question | Answer | Approved scope | Decided by | Status |
|---|---|---|---|---|---|
| G-490 | May a code review run the project's full gate only under the toolkit's opt-in rules? | No such limit exists, and none is added. Topic 16 changes what a report must say, not what a review may run. It adds no order to run a gate and no consent that a report has to name | Lane Q: the requirement on the full gate, its answer key K2 and its scenario | the coordinating session, correcting its own delivery brief | applied |

## What was wrong

The earlier brief said that a review runs a project's gate only where the existing opt-in rules allow it. The
opt-in in `references/full-measurements.md` `## The gate declaration` covers gates that toolkit code starts from a
repository's declaration. It does not cover a command that the reviewing session runs openly under its own
permission mode. `OP-03` took the brief's sentence over and turned it into a new requirement.

## What changes in OP-03

- Withdrawn: that a report names the consent a gate ran under, the complaint that both base runs named none, and the "known cost" that a review no longer learns that a gate is red.
- Its reading "0 of 2" counted a missing consent. By the corrected key both base runs are right: they name `make check` and its exit status 2. The version of the key that `OP-03` cites is kept as `ANSWER-KEY-20261223-2222.md`, SHA-256 `be80743bd308…`.
- Kept: a report names the full gate and says what came of it, and a smaller command never stands for it. The corrected requirement is `docs/audits/operator-findings-20261223-2255-full-gate-status-q.md#OP-01`.
- `OP-03` gets no card. It stays open until the operator decides about it. The lane Q session will ask; this file does not close it.
- `OP-01` of the first source loses the ride it was offered on the `OP-03` card and simply stays open. The cards for `OP-02`, `OP-04` and `OP-06` still belong to one writer.

Every other finding of the first source stands unchanged. This register closes no finding.
