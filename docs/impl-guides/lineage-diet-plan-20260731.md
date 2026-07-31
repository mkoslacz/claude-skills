# Lineage diet — plan of record (2026-07-31)

Source: chat review of 2026-07-31 (three-agent audit: recent-changes review, graph
design evaluation, skill-length audit). Deliberately **not** admitted onto the
lineage graph: the change removes the mechanisms a graph-bound flow would ride
on, and the verification criterion here is measured token/byte cost, not a
`verification_recorded` event. This file is the plan of record; implementation
happens in fresh sessions, one step per session, gates green after every step.

## Baseline (measured 2026-07-31, before any cut)

| Metric | Value |
|---|---|
| `.review-lineage/` size / files | 12 MB / 1,731 (780 uncommitted in `pending/`) |
| Event mix (945 events) | 92% bookkeeping, 5% findings-carrying, 3% verification |
| `references/lineage-v4.md` | 128,021 B (~32k tokens), cited by 11/18 skills |
| Full `project-cases` read | 479,563 B (~120k tokens) |
| Real invocation cost | start-impl ~268 KB; extended-code-review ~210 KB; impl-guide ~210 KB; session-wrap-up ~199 KB (+480 KB re-derivation ritual); latest-changes-review ~41 KB |
| SKILL.md mass / references mass | 555 KB / 511 KB; ~65–70 KB duplicated prose |
| Lineage code / tests | 17,735 / 35,759 LOC; 962 tests green; ruff+mypy clean |

## Invariants — what survives every cut

1. **Single-writer closure**: only impl-verify sets `verified_resolved`.
2. **Unadmitted-row lint**: findings written in a report but never admitted stay
   loudly visible (this caught 56 real drops).
3. **Stale-head detection**: planning against moved code is still refused —
   rebound to plain `git` commit SHA on a clean tree instead of custom snapshots.
4. Review-area content (the 24/28/18-area checklists) is untouched.
5. Gates (`unittest`, `ruff`, `mypy`, ShellCheck, Node) green after each step;
   normal version bump + annotated tag per step.

## Steps, in order (one fresh session each)

### Step 1 — kill the full `project-cases` ritual (small, isolated) — DONE (1.32.0)
Add a summary mode to `project-cases` (counts per outcome + IDs of open cases
only). Repoint the CLAUDE.md Known-Issues re-derivation and session-wrap-up at
it; full dump stays available behind an explicit flag for per-case reads.
**DoD**: re-derivation reads ≤ ~5 KB (was 480 KB). Contract tests updated.

**Measured 2026-07-31 at `evt_session_wrapup_final_movement_20260731`:** census
4,629 B against the full projection's 479,563 B for the same 248 cases — same
four outcome numbers, same 95 active IDs, 99.0% less to read. Shipped as
`project-cases --summary`, opt-in: the default output stays byte-identical
because `extended-code-review`, `redo-code-review` and `open-threads` read
all-case titles and attempt counts, so "full dump behind an explicit flag" is
`--case-id` for per-case history, not a changed default. Two deviations worth
carrying into Step 2: the census lists *active* cases (`outcome` not in
`INACTIVE_OUTCOMES`), not `outcome == "open"`, because `regressed` is live work
and dropping it would be a silent truncation; and the title comparison in
`#### Matching a described subject to a case` keeps the full-graph read, since
the census drops the only text there is to compare. 982 tests green, ruff and
mypy clean, branch coverage 78.2% (78.1% before).

### Step 2 — graph cutover to a lean root (the big one)
Use the existing archive-to-fresh-root cutover: old root archived byte-for-byte,
never repaired in place. Before cutover, export the 95 open cases once to a
plain markdown backlog snapshot in `docs/` (id, title, state, evidence links).
The fresh root drops: custom snapshots (`snapshot.py` manifests), attempt
headers/receipts, `pending/` staging (add GC for what remains), the 5-state
resolver theatre (keep the stale-head check on commit SHA), legacy subcommands.
Target ~6 CLI subcommands. **Inventory first**: grep every consumer of
`create_snapshot`/attempt-header/receipt paths before deleting (the "a fix that
names its sites will be incomplete" gotcha applies in reverse — deletions must
enumerate all call sites, then an absence test pins the pattern out).
**DoD**: `.review-lineage/` fresh root < 1 MB; zero files in `pending/` after a
full review→plan→impl→verify cycle; lineage LOC roughly halved with tests
following; all three surviving invariants demonstrably still fire (one forced
negative test each).

### Step 3 — rewrite the contract: 128 KB → ~15–25 KB
Only after Step 2 fixes what exists. One operating contract with the rules an
agent must obey; detail sections move to on-demand reference files read only on
the error paths that need them. Old contract stays archived for legacy reads.
**DoD**: mandatory-read footprint of every graph skill drops by ≥ 90 KB;
exact-string contract tests rewritten alongside (26/50 test files read
markdown — budget real time for this; it is the main cost of this step).

### Step 4 — deduplicate skill prose
One shared `references/review-ingress.md` replaces the per-skill ingress
recipes; terminal-continuation blocks collapse to marker + pointer; drop the
restated NEXT-STEP-FACTS / graph-freshness paragraphs. Split impl-guide
(--active-backlog to a load-on-use reference; rationale essays to
pipeline-notes). **DoD**: ≥ 60 KB removed from SKILL.md mass; no skill's
mandatory entry > ~60 KB total; enumeration tests green.

### Step 5 — verification run (the "puść testowo" step)
On the lean system, run one real cycle on this repo: small review →
impl-guide → start-impl (1–2 cards) → impl-verify. Measure and record
against the baseline table above: entry bytes per skill, bytes written per
cycle, `pending/` residue, wall-clock. **DoD**: per-cycle lineage overhead
≤ 20% of baseline; the three invariants each demonstrated once in the live run.

## Execution: model & effort per step

| Step | Model | Reasoning effort |
|---|---|---|
| 1 — project-cases summary flag | Sonnet 5 | medium |
| 2 — cutover + machinery removal | Fable (or Opus 5) | high (xhigh on Opus 5) |
| 3 — contract rewrite 128K→~20K | Opus 5 | high |
| 4 — prose dedup + impl-guide split | Opus 5 | medium |
| 5 — verification run + measurements | Sonnet 5 | medium |

Effort scales with the risk of silent breakage (incomplete deletion, assertions
loosened instead of rewritten), not with diff size. One session = one step.

## Explicitly rejected

- Running this through the full pipeline (impl-guide → start-impl with parallel
  workers): the cards would be tightly coupled on the same files (contract,
  every SKILL.md, contract tests), so parallelism buys nothing; the ceremony
  cost lands on exactly the thing being cut; and Step 2 removes mechanisms
  (snapshot-bound attempts) that start-impl would be riding mid-flight.
- Implementing in the session that wrote this plan (standing rule: plan and
  implementation in separate sessions).
- Migrating open cases event-by-event onto the fresh root: a one-time markdown
  export is the cheaper, honest form — and doubles as the first test of the
  lean world.

## Risks

- Prose-pinning tests make every prose cut a code change; Steps 3–4 are mostly
  test rewriting. Mitigation: cut whole sections, not sentences.
- `snapshot.py` also digests report artifacts for ingress admission — the Step 2
  inventory decides what minimal digesting survives (single-file sha256 of the
  report is enough; the repo-wide manifest is what dies).
- Sequencing: Step 3 before Step 2 would write a contract for machinery that is
  about to change; keep the order.
