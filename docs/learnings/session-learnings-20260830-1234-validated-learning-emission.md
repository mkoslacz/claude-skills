*plumbrule v12.0.1*

# Session learnings — validated learning emission

**Generated:** 2026-08-30 12:34:08 +0200
**Toolkit version:** 12.0.1
**Target repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** config: /Users/botmateusz/.config/plumbrule/config.json (`skills_root`)

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | `/Users/botmateusz/.codex/sessions/2026/08/30/rollout-2026-08-30T10-41-07-01a051d4-6009-75c3-a876-ce01cd8299f7.jsonl` | 13276919 | bounded JSONL scan plus `stat -f '%z'` | bounded scan; audit result at transcript line 709 |
| workflow-journal | not supplied | — | — | not supplied; claim narrowed |
| gate-log | current command outputs | — | repository-owned test and guard commands | read; no browser or external-system evidence used |
| repository state | `/Users/botmateusz/workspaces/claude/claude-skills` | — | `git rev-parse HEAD`; `git status --short` | read at `8a7bdd5c8c84b24bdb8ce39dde2eb914d79f6d5e`; one unrelated untracked specification excluded |

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | none observed | `git show --stat --oneline 8a7bdd5` | one guard implementation commit | The supplied repository evidence shows one implementation of the barrier, not repeated gate execution. |
| stale dispatch base | none observed | `git rev-parse HEAD` | `8a7bdd5c8c84b24bdb8ce39dde2eb914d79f6d5e` | The repair and its verification used one current toolkit checkout. |
| repeated research | observed, necessary verification | three non-overlapping corpus triage partitions followed by one whole-corpus check | 33 pending historical entries partitioned once; 12 files and 36 entries checked together | Independent partitions reduced latency; the final corpus read had a different checkpoint and consumer. |
| serialization | none admissible in bounded learning evidence | `git status --short` | only an unrelated untracked specification remained | No serialized learning write or ingest retry was established from repository state. |
| knowledge in prompts instead of skills | observed, duplication | `git show --stat --oneline 8edc2b3`; `git show --stat --oneline 8a7bdd5` | nine learning files repaired; then one shared guard and two skill contracts added | The exact table invariant had depended on prose compliance and allowed the same malformed shape to recur before it became executable policy. |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| Malformed candidate-table syntax recurred across learning reports before the shared guard existed | duplication | bounded transcript audit at line 709; `git show --stat --oneline 8edc2b3` | 12 affected entries in 6 reports; 9 learning files committed after repair | The same producer invariant failed repeatedly with the same consumer and no intervening executable policy. |
| The repaired corpus was checked again after adding the producer and intake barrier | verification | `python3 references/learning_report_guard.py check --root . --corpus --strict-emission --json` | 12 files; 36 entries; 0 defects | The checkpoint changed from malformed input to repaired committed input, and the final reader is the code-owned ingest preflight. |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | validated session-learning emission | `session-learnings/SKILL.md`; `ingest-learnings/SKILL.md`; `references/learning_report_guard.py` | `git show --stat --oneline 8edc2b3`; `git show --stat --oneline 8a7bdd5` | nine learning files repaired; one shared guard and two enforced skill barriers added | duplication | Keep the mandatory code-owned prewrite, postwrite, and whole-corpus validation barrier with mutation-tested enforcement. | A malformed candidate separator or raw cell pipe is rejected before the final write, while a valid report has identical prewrite and postwrite labels and fingerprints. | `python3 references/learning_report_guard.py check --root . --corpus --strict-emission --json` | 12 files; 36 entries; 0 defects; 82 relevant module tests passed |

## Empty lenses

- Gate duplication: no admissible duplicate gate run in the bounded evidence.
- Stale dispatch base: no stale base was measured.
- Serialization: no admissible learning-work serialization claim from repository evidence.
