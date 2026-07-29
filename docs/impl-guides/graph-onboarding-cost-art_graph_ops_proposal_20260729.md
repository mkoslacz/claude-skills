# What to build

- **Producer:** `impl-guide-proposal`
- **Artifact:** `art_graph_ops_proposal_20260729`
- **Run:** `run_graph_ops_proposal_20260729`
- **Date:** 2026-07-29
- **Toolkit version:** 1.25.0
- **Source:** the operator's own request, stated in session, mid-run. Third of
  three; the first two are already finalized and hashed, and a case may only be
  planned from the artifact that observed it.

The operator asked for each of the three below to be **checked against the
skills first** and added only where it is missing. That check was run and its
result is recorded per item.

## Measurements this proposal was written against

**Routing preflight coverage**, taken over all 17 `*/SKILL.md` in this
repository, case-insensitively:

- **Runs it: 10** — `conversion-review`, `extended-code-review`, `impl-guide`,
  `impl-verify`, `merge-reviews`, `product-review`, `redo-code-review`,
  `session-wrap-up`, `start-impl`, `ux-review`.
- **Does not: 7** — `brain-memory`, `design-prototype`, `kickstart`,
  `latest-changes-review`, `learn-project`, `legal-review`, `vault-review`.

Five of the seven have a stated reason in `CLAUDE.md`; two of them —
`legal-review` and `vault-review` "not being graph nodes" — are already listed
there as unobserved debt.

**Reviews reporting open graph threads.** `extended-code-review/SKILL.md`
contains no reference to open cases, `project-cases`, or outstanding work.
`redo-code-review/SKILL.md` names `project-cases` once, at line 211, inside its
post-report procedure — for re-deriving `CLAUDE.md`, not for the report. **No
review report format has a section for what the graph still holds open.**

**Graph command cost**, measured on this repository's ledger at 434 events:

| step | time |
|---|---|
| raw read of all 434 event files | 0.29 s |
| read + `json.loads` of all 434 | 0.06 s |
| `check_registered_documents` (82 documents) | 0.42 s |
| **`load_graph`** | **33–82 s** |
| `lint` end to end | 42–60 s wall at ~5 s CPU |

`cProfile` on one `load_graph`: **9,479,827 `copy.deepcopy` calls, 102 s of 120 s
cumulative**, against `build_graph`'s own 7.5 s. The source is
`_clone_projection` in `lineage/model.py`, called **once per event — 434 times —
each deep-copying the entire materialized state**, including
`event_ref_snapshots`, which by the end holds one ref set per event. The cost is
therefore quadratic in ledger length, and the ledger only grows.

This is not incidental. `_require_complete_postflight` runs a full `lint` inside
every ingress, so one `ingest-findings` pays it twice. Admitting the 13
artifacts this session's other proposal is about would cost roughly 20 minutes
of wall time on this machine, and the docstring in `lineage/linter.py` still
quotes `load_graph` at **1795 ms**.

## Any skill brings an unmanaged or outdated repository onto the graph by itself

Outcome: a repository that has never used these skills, or used an older
version of them, is brought onto the lineage graph by whichever skill the
operator happens to invoke, without the operator having to know that a
bootstrap, a migration or a cutover is what is needed.

**Check result: the mechanism exists, the guarantee does not.** `## Routing
preflight`, `### Partial start from what the invocation has`, `###
Partial-bootstrap ingress` and the legacy archive-to-fresh-root cutover already
cover every state; 10 of 17 skills run them. What is missing is that the
remaining seven do not, that no skill states this as something the operator can
rely on, and that two of the seven are already recorded as unobserved debt for
exactly this reason.

Constraint the operator stated, in their terms: it must happen *transparently*,
on any of the skills.

Assumption being planned under, because the operator did not settle it: a skill
whose subject genuinely is not a graph node — `brain-memory` writing a vault,
`design-prototype` before the loop — states that in one line rather than
acquiring a preflight it has nothing to preflight.

## Every review report lists what the graph still holds open

Outcome: a review and a re-review each include, in the report, every case the
graph still has open — with its attempt history — so the report is the place
everything surfaces, rather than only what that run happened to look at.

**Check result: absent.** Neither review skill's report format has such a
section, and `project-cases` appears in one of them only as a post-report step.

The operator's reason, in their terms: the idea of a review is to bring
everything to the surface and potentially clear it out.

## Graph commands cost what the operator was told they cost

Outcome: `load_graph` and the commands built on it run in a time that does not
discourage using them, and their cost is stated from a measurement rather than
from a figure that has rotted.

The operator's reason, in their terms: profiling of ingest and the other graph
actions — why does it take this long, as it just did.
