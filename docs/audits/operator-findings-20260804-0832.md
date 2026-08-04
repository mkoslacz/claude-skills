# Operator findings — an autonomous review-cycle orchestrator, and a closure the vocabulary cannot express

## Review moment
- **Date:** 2026-08-04 08:32
- **Branch:** `main`
- **Commit:** `9e0db68` — docs: independent verification of both 2140 guides [IV-01..IV-05, IV-01..IV-02]
- **Source:** operator conversation, 2026-08-04, immediately after the 2140 dual-guide round closed
- **Reviewer:** operator (Mateusz), recorded by Claude
- **Toolkit version:** 5.9.0

## Context

Two things surfaced while the operator triaged the round's ten open refs.

**First, a capability request.** The toolkit has nineteen skills and no way to run the cycle they
compose. Every transition is typed by hand: the operator invokes `extended-code-review`, reads it,
invokes `impl-guide`, reads it, invokes `start-impl`, waits, invokes `impl-verify`, reads it, and
then decides whether the remaining findings warrant another `impl-guide`. `CLAUDE.md` states the
constraint that makes this deliberate — *"Review → plan → implementation → verification is
user-driven; skills do not auto-invoke one another"* — and that constraint is right: a skill that
calls another skill hides where a decision was made. But the constraint was written before the
harness offered a goal loop that can drive a sequence of *operator-authored* steps, and it is
currently doing double duty as a reason not to have the sequence written down at all.

The operator's ask, in their words: an orchestrating skill that hands a pipeline to *"pętli goal
claudea albo codexa"* and lets it run there, in two shapes — a full cycle from review through
`redo-code-review`, and a delivery-only loop of `impl-guide → start-impl → impl-verify →
outcome-review` repeated until nothing is open.

**Second, a deadlock, hit live in this conversation.** The operator directed that
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md#IV-01`
be closed as won't-do. The checker refused, correctly, and the refusal exposed a state the vocabulary
has no word for. See `OP-02`.

## Findings

| ID | Type | Severity | Location | Problem | Recommendation |
|----|------|----------|----------|---------|----------------|
| OP-01 | Missing capability | ⚠️ med. | no such file; `CLAUDE.md` "Conventions"; `impl-guide/SKILL.md` (`--goal` flag) | **The toolkit composes a cycle it cannot run.** Nineteen skills exist; the sequence that turns a review into verified, effect-measured work is carried entirely in the operator's head and re-typed every round. Measured: `grep -rln 'impl-verify' --include=SKILL.md .` returns `impl-guide/SKILL.md` and `start-impl/SKILL.md` — both only as prose references to what a human does next, never as an executable next step; no skill emits a runnable multi-step plan. The one existing seam is `impl-guide`'s `--goal` flag, which emits a handoff package for a single `implement → verify → re-plan` loop; it covers one of the four transitions the operator wants and does not reach `outcome-review` or `redo-code-review` at all. The cost is not just typing: each hand-off is a place where a step is skipped, a report goes unread, or a loop is abandoned before the open count actually reaches zero — this round ended with ten open refs precisely because nobody was driving the loop. | A new orchestrating skill that **emits a goal-loop handoff package and never invokes another skill itself**, preserving the user-driven constraint by making the *harness* the invoker while the plan stays an operator-authored artifact. Two named pipelines: `full` (review → guide → impl → verify → loop until zero → `outcome-review` → loop until zero → `redo-code-review` → loop until zero) and `delivery` (guide → impl → verify → `outcome-review`, looped). **The hard part is not the sequence, it is termination:** "until zero" is not reachable by construction — this round emitted seven new findings while closing thirteen cards, so a naive loop diverges. The skill must define a measured stall condition, a round bound, an operator gate for every decision only the operator may make (rejections, version bumps, scope changes), and a stated cost, since one full cycle is the most expensive thing in the toolkit. |
| OP-02 | Closure deadlock | ⚠️ med. | `references/review-lifecycle.md` `## Finding decisions`; `references/finding_guard.py` `_parse_decisions` | **A finding whose planned work landed but whose DoD can never be satisfied has no legal closure.** Measured, live: the operator directed a rejection of `…-2053.md#IV-01` and `check` refused it — `ERROR: … decision on …-2053.md#IV-01 conflicts with …-2140.md#IMPL-1, …-2140.md#IMPL-4; a rejection closes only work no active guide plans`. That rule is correct and load-bearing: it stops a skill silently dropping planned work. But the ref also cannot be verified. `IMPL-1` is independently `verified`; `IMPL-4` is `partial` because its DoD requires the *implementation report* to state the Node block's status, and that report is committed and immutable, so no legal edit can ever satisfy the bullet. The finding is therefore permanently open through no defect in the code, and the operator's only recorded option is to leave it. This is the same shape the `## Expected effects` presence gate was invented to avoid — an unconditional rule that deadlocks with no legal repair — reappearing in the closure vocabulary rather than in the parser. | Do **not** weaken the no-override rule; it is the only thing standing between the escape hatch and silent work-dropping. The gap is that the rule cannot distinguish *"a skill is trying to drop work it planned"* from *"the operator is closing a ref whose planned work already landed and whose remaining card cannot legally reach `verified`"*. Name the second case and give it an admissible form — most likely an operator-confirmed row that must cite the `verified` outcome already recorded for the finding's substantive card and name the specific card that cannot converge, so the closure carries its own evidence and stays auditable. The vocabulary question (a second word, versus `rejected` with a mandatory evidence cell) is a guide's decision, not this report's. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260804-0832.md#OP-01` | whether any skill emits a runnable multi-step cycle plan rather than prose about what a human does next | `ls */SKILL.md \| wc -l` for the skill count, then `grep -rln 'outcome-review' --include=SKILL.md .` | 19 skills; `outcome-review` is named in no other skill's `SKILL.md` at all, so no artifact in the toolkit sequences it after verification — the cycle exists only in the operator's head |
| `docs/audits/operator-findings-20260804-0832.md#OP-02` | whether an operator can close a finding whose planned work landed and whose remaining card cannot reach `verified` | write the decision row and run `python3 references/finding_guard.py check --root . --base HEAD` | exit 1, `ERROR: … a rejection closes only work no active guide plans`; the ref stays open with `verification open` and evidence `…:partial, …:verified` |

## Boundary

Binding on any guide built from this report:

- **No skill auto-invokes another.** `CLAUDE.md`'s constraint stands. The orchestrator emits a plan
  the harness executes; it does not call `impl-guide` or `start-impl` itself. A guide that makes one
  skill invoke another has misread this finding.
- **No unbounded loop.** `CLAUDE.md` already names loops and retries as a class needing an explicit
  bound. "Until zero" without a stall condition and a round bound is exactly that class.
- **No new closure mechanism for OP-02 beyond the two that exist.** `verified` and an
  operator-confirmed decision row remain the only closures. Widening what a decision row may say is
  in scope; a third closure path is not.
- **The no-override rule is not weakened.** Any carve-out must be narrower than the rule, must be
  operator-confirmed, and must carry evidence a later reader can re-derive.
- **No persisted state.** The orchestrator writes a plan and reads the graph; it adds no registry,
  event log, or run history. `finding_guard.py open` is the loop's only progress measurement.
- **`CHANGELOG.md` and `version.txt` stay out of a card's scope** — one bump commit after the round.

## Handoff
- Source: `operator request`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `raised by the operator on 2026-08-04 at commit 9e0db68; OP-02 measured live — the checker refused the directed rejection with the quoted error and the ref remains open`
- Next: `/impl-guide docs/audits/operator-findings-20260804-0832.md`
