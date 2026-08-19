# Operator findings — two skills the session-waste analysis has no home for

**Generated:** 2026-08-19 14:40:00
**Source:** operator instruction of 2026-08-19 — build a `session-learnings` skill that runs in any
session and records what that session repeated, writing its report into the skills repository; and an
`ingest-learnings` skill in the skills repository that digests those reports across runs, tracks what
has been ingested, and mints findings from the ones worth it
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`

## Why now, and why the shape is already known

`docs/audits/operator-findings-20260819-1230-session-waste.md` exists because the operator asked one
question about one session and the answer took five lenses, 35 workflow journals and 47 gate logs.
**Seventeen findings came out, two of them critical**, and every one names a skill that should change.
That analysis was hand-built and will not happen again by itself.

Two things about it are worth encoding rather than repeating. The lenses that produced signal were
gate duplication, stale dispatch base, repeated research, serialization, and knowledge living in
prompts instead of skills. And the rule that kept it honest was the one separating **verification
from duplication** — the same figure measured twice by two parties is a second look and is what
caught, in this session alone, a corpus figure four later measurements contradicted, a recommendation
that would have shipped a guard failing against correct code, and an integration defect neither
workstream could see. A skill that cannot tell those apart would cut the only mechanism that catches
anything.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ med. | New capability / session retrospection | There is no skill that measures a session's own waste. The 17-finding analysis this instruction follows was assembled by hand from the transcript, the workflow journals and the gate logs, and nothing makes it repeatable — least of all in another repository, where the operator's stated intent is that it should run. A `session-learnings` skill should take the session's own evidence and produce **one** learnings report, written into the **skills repository** rather than the repository being worked on. Writing it into the target would be a defect, not a convenience: a findings table in a target project's `docs/audits/` either mints a permanently open finding there or is an INACTIVE artifact, and neither is what a cross-repository learning is. The skill must carry the verification-is-not-duplication rule explicitly, must never read a multi-megabyte transcript whole (9.6 MB measured here), and must require every claim to name the command that produced it — this session's own triage measured 66% of a two-week-old backlog as already decayed, so an unmeasured retrospective claim is worth nothing. |
| OP-02 | ⚠️ med. | New capability / learning intake | Learnings written by `session-learnings` accumulate with no reader. An `ingest-learnings` skill in the skills repository should sweep that folder across runs, decide per learning whether it becomes a finding in this repository's graph, and record that decision durably. The state — `open`, `ingested`, `rejected` — must be **derived from the Markdown**, exactly as the lifecycle graph is: this repository has one in-memory derivation and no persisted graph, event store, sidecar or receipt, and adding a second state store for learnings would be the registry the lifecycle contract forbids without a measured failure. Ingestion must also refuse to mint a finding that duplicates one already open; the same subject re-entering under a fresh identity is the failure mode `review-cycle`'s own terminator §5 exists to catch, and an unguarded intake would manufacture it on purpose. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260819-1440-session-learnings-skills.md#OP-01` | whether a session-retrospection skill exists and is discovered | `bash -c 'ls -d session-learnings 2>/dev/null &#124;&#124; echo absent; python3 tools/skill_payload_budget.py 2>/dev/null &#124; head -1'` | `absent` |
| `docs/audits/operator-findings-20260819-1440-session-learnings-skills.md#OP-02` | whether a learnings-intake skill and its corpus exist | `bash -c 'ls -d ingest-learnings docs/learnings 2>/dev/null &#124;&#124; echo absent'` | `absent` |

## Requirements the cards must carry

These are not the cards; they are the constraints a card would otherwise have to rediscover, each one
measured in this session.

**`session-learnings`**

1. Runs in **any** repository. The target repository is where the evidence is; the skills repository
   is where the report goes. Resolve the skills repository from an explicit argument first, and fall
   back to a config file the way `brain-memory` resolves its vault — never guess a path from another
   host, and report the resolution rather than assuming it.
2. Writes exactly **one** report per invocation, under `docs/learnings/` in the skills repository,
   minute-stamped — a same-day rerun would otherwise rewrite a committed artifact and deadlock against
   the immutability guard.
3. The report is a **learning**, not a lifecycle artifact. It carries no `## Findings` table, no
   `## Handoff`, and no finding IDs the graph would parse. `ingest-learnings` is what turns a learning
   into a finding; a learnings file that mints identities would put two authorities on one graph.
4. Carries the five lenses that produced signal here, and the rule that **verification is not
   duplication** — with the instruction to state, for every repetition found, which of the two it is.
5. Never reads a transcript whole; streams or greps it. Measured: 9.6 MB in this session.
6. Every claim names the command that produced it and its numbers. A claim without one is dropped, not
   softened.
7. Says plainly when a lens finds nothing. An empty lens is a result.

**`ingest-learnings`**

1. Runs in the skills repository, over `docs/learnings/`.
2. Derives each learning's state from Markdown — no registry, no event log, no JSON sidecar. The
   natural carrier is a decision table in an ingest report that names the learning file and the
   entry, in the same shape `## Finding decisions` already uses for findings.
3. Three states, and the vocabulary is deliberate: `ingested` (it became a finding — name the finding
   ref), `rejected` (it will not, with the reason and a revisit condition), `open` (not yet judged).
4. **Refuses to mint a duplicate.** Before creating a finding it checks the open set — the same
   subject re-entering under a new identity is exactly what `review-cycle`'s terminator §5 exists to
   catch, and an intake that manufactures it would defeat the cycle's own stall detection.
5. Emits findings the ordinary way: one operator-findings report with stable IDs, expected effects
   with executable readings, and a five-field `## Handoff` — so what it produces is indistinguishable
   from any other source and needs no special case anywhere downstream.
6. Is idempotent: re-running it over an unchanged corpus produces no new findings and no new report.

## Handoff
- Source: `operator instruction of 2026-08-19`, and `docs/audits/operator-findings-20260819-1230-session-waste.md` as the worked example both skills generalize
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `8847c12`; the 17-finding session analysis assembled by hand from a 9.6 MB transcript, 35 workflow journals, 47 gate logs and 82 commits; neither `session-learnings/` nor `ingest-learnings/` nor `docs/learnings/` exists at HEAD
- Next: `/impl-guide docs/audits/operator-findings-20260819-1440-session-learnings-skills.md medium`

## Boundary

Neither skill may become a second lifecycle. `session-learnings` observes and records; it closes
nothing, reopens nothing, and mints no identity. `ingest-learnings` is the only one of the two that
touches the graph, and it does so through the ordinary source-report route rather than by writing into
the graph directly.

Both are new `SKILL.md` files and therefore new entries in every place this repository counts skills —
the skill map in `CLAUDE.md`, `AGENTS.md` and `README.md`, the `install.sh` symlink sweep, the routing
fixtures, and the context-budget families. The routing sweep thresholds on a **ratio to the winner**,
so a new skill's description can push unrelated skills over 0.5 without any of their scores changing;
the fix for that is a named `allowances` entry, never a threshold change.
