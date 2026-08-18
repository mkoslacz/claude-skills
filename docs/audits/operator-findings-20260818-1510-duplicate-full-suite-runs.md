# Operator findings — every role runs the full suite twice, and the first run is redundant

**Generated:** 2026-08-18 15:10:00
**Source:** operator observation in session, 2026-08-18 — "czy przy okazji nie powinniśmy poprawić tego że verify i preflighty duplikują runy testów full suite"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills` — `start-impl/SKILL.md` and `impl-verify/SKILL.md`

## What happened

`start-impl/SKILL.md:477` and `impl-verify/SKILL.md:488` both say, in identical words:

> Before this report is committed, stage it (`git add`) and **re-run** the full test suite with it
> staged — a content-level gate reads tracked files via `git ls-files`, so an unstaged report is
> invisible to it and a defect inside the report itself would ship uncaught.

The rule is right and it has caught a real defect: the round-1 staged re-run of this cycle found five
malformed `Reddened (set difference)` cells inside the implementation report itself.

The **word "re-run" is what costs**. It presupposes an earlier run, so every role executes the
documented block twice: once against the tree, then again with its own report staged. Measured across
this session's logs:

| Role | Unstaged run | Staged run | Redundant |
|---|---|---|---|
| verifier 1 | 985 tests, 1,667 s | 985 tests, 1,591 s | ~28 min |
| verifier 2 | 985 tests, 1,582 s | 985 tests, 1,357 s | ~26 min |
| integrator | 981 tests, 629 s | 981 tests, 732 s | ~10 min |
| integrator, round 2 | 985 tests, 581 s | 985 tests, 971 s | ~10 min |

Session total: **24 suite runs, 357 minutes** of test execution, of which roughly **74 minutes** is
one role measuring the same tree twice.

The staged run measures a strict superset of the unstaged run — the same tree, plus the round's own
report. There is nothing the first run can catch that the second cannot.

## What must not be cut

This is the same family as
`docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md#OP-02`, and it stops at
a different boundary. That finding moved the full-suite obligation off **wave agents** and onto the
integrator. This one does not move an obligation at all — it removes a **duplicate** of one.

- A fresh verifier still measures the whole tree **once**. That single measurement is what makes
  verification independent, and nothing here reduces it.
- The integrator still runs the block at every wave boundary. Cross-wave breakage caught late means
  the next wave builds on a broken tree, which `CLAUDE.md` records as measured twice in one round.
- Two verifiers verifying two guides still measure separately.

A fix that reads as "the verifier may run less" would be a far worse regression than the cost it
saves, and the wording must make that impossible to misread.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ medium | 6. Performance / 17. Quality Feedback Loop | `start-impl/SKILL.md:477` and `impl-verify/SKILL.md:488` mandate a staged **re-run**, so each role executes the documented gate block twice against what is, apart from its own report, the same tree. Measured this session: 24 suite runs totalling 357 minutes, of which ~74 minutes is a role measuring the same tree a second time; each verifier alone spent ~50 minutes on two runs of 985 tests. Requested outcome: state that the block is run **once, with the round's own artifacts already staged**, so the staged state *is* the measurement state rather than a second pass — and state the failure path explicitly, because that is where the removed run earns its keep: on a red staged run, unstage the report and re-run to separate a defect in the report from a defect in the tree. Cost is then paid on failure, not on every success. The wording must not be readable as licence for a verifier to measure less than the whole tree. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260818-1510-duplicate-full-suite-runs.md#OP-01` | whether either skill still instructs a role to re-run the suite after a first pass, and whether the single-run-staged rule and its failure path are stated | `grep -c 're-run the full test suite' start-impl/SKILL.md impl-verify/SKILL.md` for the duplication, and `grep -cE '\bunstage\b' start-impl/SKILL.md impl-verify/SKILL.md` for the failure path — the word boundary matters, since the adjective `unstaged` already occurs in both files and a naive `grep -ci 'unstage'` reads `1` where the imperative is absent | `start-impl/SKILL.md:1`, `impl-verify/SKILL.md:1` for the duplication; `start-impl/SKILL.md:0`, `impl-verify/SKILL.md:0` for the imperative, so the failure path is unstated |

## Boundary

This asks for one run per role instead of two, and for the failure path to be named. It does **not**
ask to weaken what any role measures, to remove the staged requirement, to let a wave agent run less
than its targeted set, or to change what the integrator owes at a wave boundary.

## Handoff

- Source: `operator observation in session, 2026-08-18`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `200da33`; 24 suite runs totalling 357 minutes measured from this session's own logs, with four unstaged/staged pairs identified by role; the mandating sentence quoted from both skills at `start-impl/SKILL.md:477` and `impl-verify/SKILL.md:488`
- Next: `/impl-guide docs/audits/operator-findings-20260818-1510-duplicate-full-suite-runs.md medium`
