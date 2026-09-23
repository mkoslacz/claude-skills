# Toolkit repair after Asystent rounds 15–16

This is delivery evidence for the toolkit, not an Asystent lifecycle report, approval, new attempt,
or finding closure. The requested scope was implemented against toolkit base
`8f36ee47bb3d2e7e60445650f37b14b249e6b21f`; the main implementation is commit
`5dba83c3aec363f921bfdd644b09e5afcd209d76`, with subsequent narrow runtime and evidence fixes.
No version bump, push, deployment, product edit or real round 17 was performed.

## Implemented behavior and regression evidence

| Requested repair | Result and discriminating evidence |
|---|---|
| Real caller and requirement verification | `impl-verify` derives expected behavior from inherited requirements, traces material callers through failure, persisted flags, retry and recovery, and tests replay versus distinct operations. Contrary green assertions and pre-existing defects cannot establish verified. Structural instruction tests plus an independent source/export review confirm both omitted product defects; see `20260923-verifier-behaviour-cases.md`. No mandatory per-card audit or extra agent was added. |
| Repeated reader admission | Protected positive/negative reader and affected-behavior readings clear execution prerequisites without closing IV. Canonical carry preserves matching evidence; newer red readings, altered reader/dependencies, negation, wrong source/card binding, writer declarations and bare checked rows do not. Actual report 0216 yields IV-07/08/09/10/11/15/16/20/21 as repaired readers, including all seven repeated corrections. |
| Attempt versus worker scope | `repair-preflight` supplies revalidated `--attempt-context`; worker `--cards` stays explicit and narrow. The round-14 continuation fixture admits the full synthetic repair and declares only Agent 1/IMPL-108; the exact historical report 2234/supplement 2255 regression at `b6d69e1975dce183e8069c6bbd357d2c5bf409d0` (15/16) independently admits 108/110/111 and declares only 108 without changing its existing ledger or repository bytes. Missing, duplicate, foreign and tampered selections refuse. Collection preserves original scope after writes; only launches require current prerequisite freshness. Existing writer receipt coverage remains unchanged. |
| Hard links in managed probes | macOS sandbox permits hard-link sources only inside the managed root; destination write containment and explicit `.git` denial remain. Real `os.link` publication/retry succeeds, 19 protected inward/outward/symlink attempts fail, and public `run-probes` detects a seeded defect. A failed host capability probe is an environment refusal before allocation, not a product failure. |
| Terminal owner integration | Public `round_close.py terminal` launches through protected Codex transport, consumes the bound fresh native owner result, gates and commits one ledger, then admits/mints and emits the driver-owned Goal handoff. `--collect` resumes a completed native result after timeout without another launch. Self-issued, substituted, continued-history, stale and incomplete returns refuse. BOUND stays blocked and never means product success. |
| Historical measurement correction | A new supplement can bind an original source absent from recovery, its original card, exact independent closure and adjudication, existing execution owner, reader file and current committed Goal digest. Fresh correction verification is required. Tests preserve prior closure and legitimately amended Goal history while rejecting foreign source, invented card, uncommitted Goal, widened scope and missing owner/verification. |
| Operator decisions | `guide-me` retains separate leading choices and accompanying questions. The actual `D1-D` / `D2-A ... approval reference` fixture preserves both choices and the question. The assistant explains and records a reference to real consent; prior fixture consent persists. Unseen content is prepared before one remaining review question, never declared approved. Conflicting choices remain unresolved independently. |

The existing reader adjudication, Global checks, canonical IV, verified-reader dependency,
round-counting and complete writer receipt tests remain part of the full gate.

## Actual terminal runtime receipt

The installed Codex runtime independently completed a fictional blocked delivery through the public
terminal command: owner `01a0cd8c-3182-74f3-ad0f-a4c1de23056b`, ledger commit
`36486b1e4a0c59bdcb3ba147f8339ee14ecf03d3`, result `BLOCKED`, `4/4`, `product_success=false`.
Its native session is `rollout-2026-09-23T11-15-12-01a0cd8c-3182-74f3-ad0f-a4c1de23056b.jsonl`.
The owner outlasted the initial wait; public `--collect` consumed its completed native result,
published through the staged gate, and emitted:

```text
review-cycle-terminal-goal-handoff/v1:blocked:804b3ff3664ced8daae020ad34fc05fa1987475472abd55d09b1e481462813bb
```

A second collection preserved that commit and marker without launching again. Public resume kept
4/4, no next launch, and both open findings. This tests real owner execution and collection on a
fictional fixture, not Asystent readiness. The separate controlled-native transport regression also
covers a clean SUCCESS fixture and refusal of invented success at BOUND.

## Actual Asystent read-only result

Read-only source HEAD remained `6f943be94df6711b6bba8b84fe51457916c790e7`. Its diagnostic task input
`docs/diagnostics/2026-09-23-post-round16-cycle-diagnosis.md` was already untracked on entry;
that status was preserved. Public commands used these exact inputs:

```sh
python3 tools/round_close.py resume --root /Users/botmateusz/workspaces/asystent-2 --guide docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md --verification docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260923-0216.md --ledger /Users/botmateusz/workspaces/asystent-2/docs/plumbrule/impl-guides/review-cycle-delivery-20260920-1531-ledger-20260923-0238.md
python3 tools/round_close.py progress --root /Users/botmateusz/workspaces/asystent-2 --guide docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md
python3 references/finding_guard.py check --root /Users/botmateusz/workspaces/asystent-2 --base HEAD
```

Results: `spent_rounds=16`, `round_bound=16`, `next_attempt=null`, `launch_admitted=false`;
five verified cards (109–113), dirty/blocked 108, 13 OP plus 21 canonical IV, 34 open total.
Open-set digest: `a9d5c6294830060c4486c36ca698977b5d1e0ae7dd08ea0a420988e516562362`.
The guard reports 132 findings, 113 cards, 34 open, 55 Git-visible artifacts, zero changed.
Progress reports no running round. The pinned round-16 regression also confirms public
`repair-preflight` refuses with BOUND and changes nothing.

## Validation and installation

Final source/test commit: `6436ef826db642b8e480a65fa5657fda50d79dbb`.

- `python3 tools/concurrent_test_run.py`: **3,774 tests, 69 modules, zero failed**, 445.5 seconds.
  This includes exact round-16 BOUND, exact 2234/2255 dispatch, synthetic round-14 continuation,
  reader evidence, historical correction, sandbox and terminal-owner regressions.
- Published coverage floors all passed: finding guard **93% / 91%**, tools **86% / 83%**,
  scratch workspace **88% / 83%**, phase contract **87% / 85%**, learning guard **98% / 95%**.
- Lossless guard passed: 1,221 findings, 1,281 cards, 45 open, 1,047 Git-visible artifacts.
  No toolkit lifecycle artifact or finding status was fabricated by this repair.
- Payload check, context rerecord/check, Ruff format/check, mypy (30 source files), and
  all tracked shell scripts' `shellcheck --severity=error` passed.
- `./install.sh` completed: **30 skills for Claude Code and 30 for Codex**, 60 local links,
  no retired links pruned. No push or deployment was performed.

The suite uses the unchanged repository discovery and quality floors. Instruction-presence
regressions are declared as prose contracts; they alone are not proof of model behavior. The
separate independent source/export checks above supply the bounded behavioral evidence for
impl-verify's two named failure cases; arbitrary future verifier compliance remains unproven.
Context payload measurements were updated through `context_budget_rerecord.py`'s existing
committed two-pass procedure. No family ceiling, skill limit, coverage threshold or version changed. The delivery maximum is
231,753 B against the unchanged 255,000 B ceiling. The largest skill is `review-cycle` at
47,702 B against the 48,000 B target; the payload tool passes and warns about its remaining 298 B.
The inherited Python environment was retained because clearing it made `markdown_it` unavailable;
the selected Python is 3.14.5 with the repository's pinned quality tools.

## Limits and preparation of the next Asystent session

- Both product defects remain: module brief publication can announce success without a file or
  retry, and distinct reserved send requests can collapse. Formal earlier verified statuses were
  preserved and are not evidence that these paths work. Asystent is not ready.
- Old reader evidence without an independently declared `Dependencies` footprint conservatively
  invalidates after non-documentary changes. New exact footprints avoid unrelated-change churn;
  any reader or declared dependency change still requires fresh independent evidence. The checker
  honors that independent footprint; it does not infer a transitive dependency graph. Red readings
  come from supported repair/dependency/Expected-effects evidence, not arbitrary prose.
- The public terminal transport currently supports a Codex orchestrator and same-guide histories.
  Unsupported runtime families/replan histories fail closed; their existing phase driver remains
  necessary. macOS is still the managed-probe platform boundary.
- OP-16 now has a narrow correction route, but its diagnostic prose alone grants no admission.
  Prepare an independent original-card adjudication and exact closure binding, then the limited
  supplement and fresh measurement. It does not reopen original acceptance or mint a recovery card.
- Preserve the actual D1-D/D2-A decisions and accepted fixture exception. Prepare OP-67's concrete
  package contents, answer the approval-reference question, and request only any still-required
  review of that prepared content. Do not invent approval of unseen content.
- Resume the exact report/ledger first. Prepare bounded product fixes, historical reader correction
  and focused independent verification on the same delivery. Any further implementation attempt
  needs a real operator budget decision; the toolkit repair itself does not raise 16/16 or authorize
  round 17. Use explicit whole-attempt context and worker subsets after such admission.

Every continuation fixture, consent and generated report in tests is synthetic and isolated.
None is proof of an Asystent repair, approval, finding closure or readiness.
