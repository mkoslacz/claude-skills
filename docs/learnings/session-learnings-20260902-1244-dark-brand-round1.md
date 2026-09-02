# Session learnings — dark-brand delivery round 1 and the travelio close-out

**Generated:** 2026-09-02 12:44:44 CEST
**Toolkit version:** 12.0.1
**Target repository:** /Users/botmateusz/workspaces/szallas-apps-master/szallasappsource
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** config, /Users/botmateusz/.config/plumbrule/config.json

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| workflow journal | `~/.claude/projects/-Users-botmateusz-workspaces-szallas-apps-master/2b76b0d1-330e-4c7f-be04-3457599abe7d/subagents/workflows/wf_5d7f15c3-dc7/journal.jsonl` | 16572 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `.../wf_a8c95851-faf/journal.jsonl` | 28524 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `.../wf_278b7503-2e1/journal.jsonl` | 9478 | `wc -c -- <path>` | bounded searches only |
| agent transcripts | `.../wf_5d7f15c3-dc7/agent-*.jsonl` | 4 files | `ls .../agent-*.jsonl \| wc -l` | bounded `rg --count-matches` only |
| agent transcripts | `.../wf_a8c95851-faf/agent-*.jsonl` | 2 files, 962735 and 1209862 | `os.stat` size and mtime | bounded only |
| target repository | `/Users/botmateusz/workspaces/szallas-apps-master/szallasappsource` | n/a | `git log --format=...`, `rg -l`, `rg -c` | bounded |
| session transcript | not supplied | n/a | no `--transcript` argument was given | not read |
| gate log | not supplied | n/a | no `--gate-log` argument was given | not read |

No `--transcript`, `--workflow-journal` or `--gate-log` arguments were supplied. The journals above
are exact paths this session already held from its own launches, not the result of a home-directory
sweep. The absent transcript and gate log narrow every claim below to what the journals and the
repository can carry.

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | none observed in the supplied evidence | `python3 <skills-root>/references/finding_guard.py check --root . 2>&1 \| rg -c '^ERROR'` | `6` | The six errors are pre-existing artifacts from 2026-08-08..13, not repeated gate runs. No gate log was supplied, so repeated dispatch invocations cannot be counted at all; this lens is unmeasured rather than clean. |
| stale dispatch base | none observed in the supplied evidence | `rg --count-matches '"type": *"started"' wf_5d7f15c3-dc7/journal.jsonl` | `4` | Four starts for two launched agents, but every agent transcript inspected reported the exact expected base. No dispatch was launched from or reported against a wrong commit. |
| repeated research | observed | `git log --format='%s' 7bbc98b..HEAD \| rg -ci 'scope line\|attempted card subset\|byte-exactly'` | `3` | Three separate corrective commits for one lifecycle-ref grammar rule, each re-deriving the same fact after the guard refused. The rule was never carried forward between authoring passes inside one session. |
| serialization | observed | `os.stat` mtime on `wf_a8c95851-faf/agent-*.jsonl` | `17:17:16` and `17:22:46`, sizes `962735` and `1209862` | Two writer agents ran with overlapping lifetimes and each ends its own work with the same pinned full suite. Their tails are five minutes apart on a machine with one CPU budget; the parallelism did not shorten the wave. |
| knowledge in prompts instead of skills | observed | `rg -l '…#IMPL-' docs/ \| wc -l` then `rg -c '^- (\*\*Attempted card subset:\*\*\|Scope:).*…#IMPL-' <two reports>` | `6` files carry the shape; `0` of them still carry it in an authoritative field | The ref-grammar rule was supplied ad hoc in three separate authoring passes and only became durable when written into `docs/project-intelligence.md` at the end. The remaining six occurrences are prose describing the defect, which is why the guard accepts both repaired reports. |
| committed invocation drift | none observed in the supplied evidence | no committed artifact path and commit were supplied as arguments for this lens | n/a | This lens runs only for explicitly supplied committed artifact paths with their named commits. None was supplied, so no prescription was validated and no command was executed. |
| declared test scope | none observed in the supplied evidence | `rg --count-matches 'flutter-3\.44\.6/bin/flutter test\\?"' wf_a8c95851-faf/agent-*.jsonl` | `0` and `0` | The pattern matched nothing in either writer transcript, so this reading establishes neither compliance nor breach. Recorded as unmeasured rather than clean; a `--gate-log` argument would settle it. |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| One lifecycle-ref grammar rule re-derived across three authoring passes | duplication | `git log --format='%s' 7bbc98b..HEAD \| rg -ci 'scope line\|attempted card subset\|byte-exactly'` | 3 | Same actor, same session, same rule, same consumer (`finding_guard`), and no state changed between passes. The second and third passes challenged nothing the first had not already established; each was a repair of the same mistake in a new field. |
| Wave-1 writer agent restarted twice from cold context | duplication | `rg --count-matches 'Request interrupted by user' wf_5d7f15c3-dc7/agent-*.jsonl` | 3 files, 1 each | Three transcripts carry the interruption marker for one launched agent. Each restart re-derived context the previous lifetime had already established, against unchanged repository state, for the same consumer. Not verification: no independent actor, no changed state, nothing falsifiable. |
| The full pinned suite run by the orchestrator after each agent wave | verification | `git log --format='%h %s' 7bbc98b..HEAD` plus the recorded suite readings `4050`, `4087` | 2 runs | Different state each time — the second ran on a tree carrying two merged branches the first had never seen — and it is the integrator's role to re-measure after a merge. The second run also caught a real failure (`docs_anchor_drift_test`) the first could not have seen. |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | lifecycle ref grammar is not carried into authoring | `references/finding_guard.py:127-136`, every skill that writes a `Handoff Scope` or `Attempted card subset` | `git log --format='%s' 7bbc98b..HEAD &#124; rg -ci 'scope line&#124;attempted card subset&#124;byte-exactly'` | 3 | duplication | State the three accepted ref shapes, and name the ellipsis as rejected, in the report templates that own those fields rather than only in the checker | corrective commits per session for ref-shape defects | `git log --format='%s' <base>..HEAD &#124; rg -ci 'scope line&#124;attempted card subset'` | 3 |
| Entry 2 | a silently restarted agent re-pays for the whole job | `Workflow` agent lifecycle; any skill that launches long-running writers | `rg --count-matches 'Request interrupted by user' wf_5d7f15c3-dc7/agent-*.jsonl` | 3 transcripts, 1 marker each, for 2 launched agents | duplication | Surface the transcript-count-versus-launch-count mismatch to the caller as soon as it appears, so a third cold start is a decision rather than a default | agent transcripts per launched agent in a run directory | `ls <run-dir>/agent-*.jsonl &#124; wc -l` against the launch count | 4 transcripts for 2 agents |
| Entry 3 | parallel writers that each end with the same long suite | `start-impl` execution plans and any wave that ends in a full-suite gate | `os.stat` mtime on `wf_a8c95851-faf/agent-*.jsonl` | tails at `17:17:16` and `17:22:46` | duplication | When two agents in one wave both end with the same whole-suite gate on one machine, sequence them or hand the gate to the integrator once | overlapping whole-suite runs per wave | compare agent transcript mtimes against the wave's own duration | 2 overlapping |

## Empty lenses

- gate duplication — no `--gate-log` was supplied; `rg -c '^ERROR'` on the lifecycle guard returned `6`, all pre-existing artifacts, which measures repository state rather than repeated gate invocation.
- stale dispatch base — `rg --count-matches '"type": *"started"' wf_5d7f15c3-dc7/journal.jsonl` returned `4`, and every inspected agent reported the exact expected base; no stale base observed.
- committed invocation drift — no committed artifact path with its named commit was supplied as an argument; the lens did not run and no command was executed.
- declared test scope — `rg --count-matches 'flutter-3\.44\.6/bin/flutter test\\?"' wf_a8c95851-faf/agent-*.jsonl` returned `0` and `0`; the pattern established nothing either way.
