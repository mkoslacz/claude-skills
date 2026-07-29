# What to build

- **Producer:** `impl-guide-proposal`
- **Artifact:** `art_active_backlog_proposal_20260729`
- **Run:** `run_active_backlog_proposal_20260729`
- **Date:** 2026-07-29
- **Toolkit version:** 1.28.0
- **Source:** the operator's own request, stated in session. No report precedes this document and none is owed — `## OPERATOR PROPOSAL` in `impl-guide/SKILL.md`.

The operator's problem, in their terms: after a redo code review and an implementation-guide run,
every still-open graph thread must have a lawful next route. New review findings alone are not a
complete backlog. The current pipeline only prints the inherited active cases in `redo-code-review`
and then plans the new source artifact, so a user can reasonably believe a remediation guide covers
everything while earlier active cases are absent.

## A redo review hands an active planning set to the planner

Outcome: a `redo-code-review` re-derives every active case immediately before finalizing and emits a
structured active-planning set alongside its existing human-readable `## Open on the graph` section.
Each row carries the canonical case ID, exact source artifact/run/ref, attempt and evidence state,
target-root disposition, and the current measurement or evidence that determines its next route.

Constraint the operator stated: this is not an age-based copy of historic findings. A case that needs
implementation, exact verification, a target scoped review, an external owner, or a blocked evidence
collection must be distinguished explicitly. The review may not silently call a missing observation a
fix or close any case.

## A redo-backed implementation guide produces complete, source-bound coverage

Outcome: when `impl-guide` receives a redo-review artifact, it turns the active-planning set into a
complete plan set rather than one illegal mixed-source guide. It creates one immutable guide per
plannable local source artifact/ref group, retains already-registered guides as coverage rather than
duplicating their cards, emits exact `/impl-verify` handoffs for implemented but unverified cases,
and emits target-scoped-review or owner-carry handoffs for foreign and external work.

Constraint the operator stated: the output contains a 100%-coverage manifest over every active case.
Each case has exactly one disposition; no case may be silently omitted, planned from a source that did
not observe it, or retried blindly after an implemented attempt. Existing source-bound V4 rules remain
in force — the feature must not weaken `MISSING_REF:source_observation` to manufacture a convenient
single guide.

## Provenance and contract tests prevent coverage regressions

Outcome: the lineage-facing planner records enough provenance to prove every plan-set row came from
the current graph projection and that every generated guide passed its ordinary source/ref resolver.
Focused tests cover the representative split: newly found source work, an already-planned case, an
implemented environmental case, a foreign toolkit case, and an external harness case.

Constraint the operator stated: an unsuccessful target review or external escalation remains visible
as its own handoff, not a false completed card. Registered guides and historical reports stay
immutable; a changed plan is a new artifact and a new graph event.
