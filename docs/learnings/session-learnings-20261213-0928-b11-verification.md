# Session learnings — B11 verification

**Generated:** 2026-12-13 09:28:13 CET
**Toolkit version:** 16.12.86
**Target repository:** /Users/botmateusz/workspaces/claude/claude-skills-b11
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills-b11
**Toolkit-root source:** argument (--skills-root)

## Evidence scope

Round 3 only. No transcript or committed invocation was supplied. The only agent journal covers the card writer.

| Class | Path | Bytes | Measurement command | Read status |
| --- | --- | --- | --- | --- |
| gate log | `.plumbrule/tmp.noindex/b11/r3/gates/5c64a682d22d0f538025c0126e4b4563603ade13/gate.log` | 26626 | `wc -c -- .plumbrule/tmp.noindex/b11/r3/gates/5c64a682d22d0f538025c0126e4b4563603ade13/gate.log` | readable, bounded search |
| gate log | `.plumbrule/tmp.noindex/b11/r3/host/gate.log` | 26626 | `wc -c -- .plumbrule/tmp.noindex/b11/r3/host/gate.log` | readable, bounded search |
| gate log | `.plumbrule/tmp.noindex/b11/r3/post.log` | 2952 | `wc -c -- .plumbrule/tmp.noindex/b11/r3/post.log` | readable, bounded search |
| gate log | `.plumbrule/tmp.noindex/b11/r3/host-run.log` | 617 | `wc -c -- .plumbrule/tmp.noindex/b11/r3/host-run.log` | readable, bounded search |
| workflow journal | `.plumbrule/tmp.noindex/b11/r3/records/agent-1-launch-context.json` | 2115 | `wc -c -- .plumbrule/tmp.noindex/b11/r3/records/agent-1-launch-context.json` | readable, bounded search |
| workflow journal | `.plumbrule/tmp.noindex/b11/r3/preintegration.json` | 5155 | `wc -c -- .plumbrule/tmp.noindex/b11/r3/preintegration.json` | readable, bounded search |
| workflow journal | `/tmp/plumbrule-writer-checks/30f5cc5f8913ed87-agent-1.jsonl` | 2958 | `wc -c -- /tmp/plumbrule-writer-checks/30f5cc5f8913ed87-agent-1.jsonl` | readable, bounded search |

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
| --- | --- | --- | --- | --- |
| gate duplication | two green checkpoints | `rg --count-matches 'QUALITY GATES OK' .plumbrule/tmp.noindex/b11/r3/gates/5c64a682d22d0f538025c0126e4b4563603ade13/gate.log .plumbrule/tmp.noindex/b11/r3/host/gate.log` and `git rev-list --count 5c64a682..d351d5a7` | 1 + 1, two intervening commits | The implementation result and protected verification admission have different consumers. |
| stale dispatch base | none observed in the supplied evidence | `rg --count-matches '01bafe433a71722761798ea3b2347ff75e32a42f' /tmp/plumbrule-writer-checks/30f5cc5f8913ed87-agent-1.jsonl` | 6 matching checks | The recorded checks used the reserved base. |
| repeated research | none observed in the supplied evidence | `rg --count-matches "transcript&#124;research_log&#124;authoritative_invocation" .plumbrule/tmp.noindex/b11/r3/records/agent-1-launch-context.json` | 0 matches | No research log supplied. |
| serialization | one host queue wait | `rg -o -m 1 'acquired after [0-9]+s' .plumbrule/tmp.noindex/b11/r3/host-run.log` | 100 s | Exclusive host measurement delayed the verification gate. |
| knowledge in prompts instead of skills | none observed in the supplied evidence | `rg --count-matches "transcript&#124;research_log&#124;authoritative_invocation" .plumbrule/tmp.noindex/b11/r3/records/agent-1-launch-context.json` | 0 matches | No prompt sequence supplied. |
| committed invocation drift | none observed in the supplied evidence | `rg --count-matches "transcript&#124;research_log&#124;authoritative_invocation" .plumbrule/tmp.noindex/b11/r3/records/agent-1-launch-context.json` | 0 matches | No authoritative invocation artifact supplied for comparison. |
| declared test scope | one scoped writer | `rg --count-matches 'tests/test_probe_runner.py' .plumbrule/tmp.noindex/b11/r3/records/agent-1-launch-context.json` and `rg --count-matches 'tests.test_probe_runner' /tmp/plumbrule-writer-checks/30f5cc5f8913ed87-agent-1.jsonl` and `rg --count-matches 'concurrent_test_run' /tmp/plumbrule-writer-checks/30f5cc5f8913ed87-agent-1.jsonl` | 3 file mentions, 5 module or file checks, 0 whole suites | Agent 1 owned the Swift module checks. The integration owner ran the full suite. |
| launch rung | one mutating writer | `rg --count-matches 'gpt-6.2-sol  low     agree' .plumbrule/tmp.noindex/b11/r3/preintegration.json` and `git diff --shortstat 01bafe43 4d86967f` | 1 agreement, 2 files changed, 59 insertions(+), 7 deletions(-) | Agent 1 ran gpt-6.2-sol at low effort. |
| guard failure classification | unclassified | `git ls-files 'docs/cycle-state/*20261212-2057*failure*'` and `rg --count-matches 'the replanned guide.s first attempt .* is committed' .plumbrule/tmp.noindex/b11/r3/post.log` | 0 registers, 1 refusal | Reconstructed from the round 3 post-publication log. The attempt already existed when collection tried to admit it again. The repair covered all three Swift sites. |
| holistic pass | publication changes replay eligibility | `rg --count-matches 'the replanned guide.s first attempt .* is committed' .plumbrule/tmp.noindex/b11/r3/post.log` | 1 refusal | An existing bundle and a lifecycle-only gap covered the later tree. This observation is specific to the first replan attempt. |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
| --- | --- | --- | --- | --- |
| Full quality block | verification | `rg --count-matches 'QUALITY GATES OK' .plumbrule/tmp.noindex/b11/r3/gates/5c64a682d22d0f538025c0126e4b4563603ade13/gate.log .plumbrule/tmp.noindex/b11/r3/host/gate.log` | 2 | Publication changed the tree. Independent admission requires that precise commit. |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | Replan publication evidence | tools/round_evidence.py | `rg --count-matches 'the replanned guide.s first attempt .* is committed' .plumbrule/tmp.noindex/b11/r3/post.log` | 1 refusal | verification | Document the existing round_gaps and merge_collections route for a committed first attempt. | Post-publication refusals on the next equivalent run | `rg --count-matches 'the replanned guide.s first attempt .* is committed' .plumbrule/tmp.noindex/b11/r3/post.log` | 1 |

## Empty lenses

- stale dispatch base — `rg --count-matches '01bafe433a71722761798ea3b2347ff75e32a42f' /tmp/plumbrule-writer-checks/30f5cc5f8913ed87-agent-1.jsonl`. The recorded checks used the reserved base.
- repeated research — `rg --count-matches "transcript|research_log|authoritative_invocation" .plumbrule/tmp.noindex/b11/r3/records/agent-1-launch-context.json`. No research log supplied.
- knowledge in prompts instead of skills — `rg --count-matches "transcript|research_log|authoritative_invocation" .plumbrule/tmp.noindex/b11/r3/records/agent-1-launch-context.json`. No prompt sequence supplied.
- committed invocation drift — `rg --count-matches "transcript|research_log|authoritative_invocation" .plumbrule/tmp.noindex/b11/r3/records/agent-1-launch-context.json`. No authoritative invocation artifact supplied for comparison.
