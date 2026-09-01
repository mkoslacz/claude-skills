# Implementation Guide — toolkit contracts the toolkit cannot satisfy

**Toolkit version:** 12.0.1
**Source:** `docs/audits/merged-review-v4.md`
**Generated:** 2026-08-31 11:02:00 CEST
**Severity filter:** medium
**Start profile:** default

## Scope and triage

Three ❌ critical operator findings from `docs/audits/merged-review-v4.md`, all above the `medium`
floor, all becoming cards. None is proposed for rejection and none is `landed`. The merge is a
presentation projection: every card below cites its **original** `path#ID`, never a merge row.

### Cycle count per subject

| Finding | Subject | Prior cycles naming the subject | Gate |
|---|---|---|---|
| `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md#OP-01` | standalone continuation rehydration | 0 — never carded before; measured for the first time on 2026-08-31 | no gate |
| `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-01` | published report-commit template shape | 0 — never carded before | no gate |
| `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-02` | reader admission of the committed commit shape | 0 — never carded before | no gate |

No subject here has consumed a prior cycle, so no non-convergence arm fires.

---

### IMPL-01: Let a standalone Goal package rehydrate

**Source:** `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md#OP-01`
**Severity/Priority:** ❌ critical
**Workstream:** A — delivery phase machine
**Wave:** 1
**Reasoning tier:** high

#### Context

`DeliveryPhaseMachine.rehydrate_continuation` documents itself as "the sole nonzero entry" into a
delivery chain — the only way a cycle that hit any `stop()` reopens as a new bounded run. It
requires `terminal_context.parent_cycle` to equal `package_identity.parent_cycle`.

`ContinuationPackageIdentity.__post_init__` (`references/review-cycle-phase-contract.py:1706`)
validates that field with an unconditional `_exact_markdown_path`. Both sibling readers of the same
field exempt the `STANDALONE_PARENT_CYCLE` sentinel `none — standalone goal`:
`TerminalPackageContext.__post_init__` at `:489` and the package-context normaliser at `:560`. Two
of three sites exempt it; the continuation arm is the outlier.

So for a standalone package the two constraints are jointly unsatisfiable, and rehydration is
refused before any evidence is examined. This is not theoretical: it fired on the learning-ingest
cycle, whose round 1 stopped at a `StopReason.GLOBAL_GATE` and whose round 2 then had no admission
route and had to proceed as an operator-authorized continuation instead.

#### Reading at guide time

Copied verbatim from the source finding's `## Expected effects` row:

- **Observable:** whether the two package-identity contracts agree about the standalone sentinel
- **Read how:** From the repository root run `python3 -c 'exec('"'"'import importlib.util,sys,json\ns=importlib.util.spec_from_file_location("pc","references/review-cycle-phase-contract.py")\npc=importlib.util.module_from_spec(s);sys.modules["pc"]=pc;s.loader.exec_module(pc)\nD=dict(goal_doc="docs/impl-guides/g-goal.md",goal_sha256="0"*64,first_guide="docs/impl-guides/g.md",severity_floor=pc.SeverityFloor.MEDIUM,start_profile="default",business_criterion_ids=("BC-1",))\ndef ok(f):\n try:\n  f(pc.STANDALONE_PARENT_CYCLE);return True\n except Exception:\n  return False\nprint(json.dumps({"continuation_identity":ok(lambda p:pc.ContinuationPackageIdentity(parent_cycle=p,**D)),"terminal_context":ok(lambda p:pc.TerminalPackageContext(parent_cycle=p,entry_guide="docs/impl-guides/g.md",**D))},sort_keys=True))\n'"'"')'` and record the printed object.
- **Value at emission:** `{"continuation_identity": false, "terminal_context": true}` — the two sibling contracts disagree, and the continuation arm is the one that refuses

#### What to do

1. Make the continuation arm treat `parent_cycle` exactly as its two siblings already do: a
   repository-relative Markdown path **or** the `STANDALONE_PARENT_CYCLE` sentinel, and nothing
   else. Read all three sites before editing so the admitted set is identical, not merely similar.
2. Add no new state store, registry, sidecar, cache, or second lifecycle representation. This is a
   validation predicate change, not a new mechanism.
3. Cover the standalone arm end to end: a test that drives `rehydrate_continuation` to a successful
   machine for a standalone package, and a paired control that does the same for a parented one, so
   a future regression on either arm is visible. The two arms must differ only in `parent_cycle`.
4. Check whether any other consumer of `parent_cycle` makes the same unconditional assumption and
   fix the class, not only the one line. If the class is exactly these three sites, say so.

Follow the pattern in: `TerminalPackageContext.__post_init__` at `:489`, which already expresses
the intended predicate.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The source reading prints `{"continuation_identity": true, "terminal_context": true}` at exit 0.
- [ ] `rehydrate_continuation` returns a usable machine for a standalone Goal package, proven by a
      test whose parented control differs from it only in `parent_cycle`.
- [ ] Every value the continuation arm refused before that it should still refuse is still refused:
      an empty string, a non-Markdown path, and an arbitrary prose sentence each still raise.
- [ ] No new registry, event log, sidecar, cache, or second lifecycle state store is introduced.
- [ ] `references/review-cycle-phase-contract.py` holds its 85% branch-coverage floor.
- [ ] Existing tests pass; Ruff format, Ruff check and mypy pass.

#### Edge cases

- A standalone package whose `parent_cycle` is the sentinel rehydrates; one whose `parent_cycle` is
  a real plan path also rehydrates; nothing else does.
- A `parent_cycle` that merely resembles the sentinel — different dash, trailing space, different
  case — is still refused, because the sentinel is an exact constant.
- `terminal_context.parent_cycle` and `package_identity.parent_cycle` must still be required equal;
  admitting the sentinel must not weaken that equality.
- A parented package's behaviour is byte-identical before and after this change.

#### Test scenarios

- **Unit:** the three `parent_cycle` sites admit the same set. Mutation: revert the continuation
  arm to the unconditional path check; the standalone case must redden.
- **Integration:** `rehydrate_continuation` builds a machine for a standalone package and the
  parented control still builds. Mutation: drop the sentinel from the admitted set; the standalone
  integration test must redden while the parented one stays green.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-02: Teach the report reader the committed commit shape

**Source:** `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-02`
**Severity/Priority:** ❌ critical
**Workstream:** B — report-content reader
**Wave:** 1
**Reasoning tier:** high

#### Context

`report_result_commit` in `tests/test_report_content_contract.py` matches a report's declared result
commit only as a **backticked** full SHA. Two committed lifecycle reports carry it unbackticked —
`…-verify-report-20260830-2318.md` (`- **Commit:** ` + bare SHA) and
`…-iv-guide-20260831-0002-impl-report-20260831-1016.md` (`- **Result commit:** ` + bare SHA) — because
both authors followed the published templates, which is `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-01`.

Those reports are committed lifecycle artifacts and therefore immutable. The corpus cannot be
greened by editing them, so the full Python regression stays red on their account, and a red
regression fails the `quality gates` global check `DeliveryPhaseMachine.accept_verification`
requires — which stops every later verification of the package. Measured:
`python3 -m unittest tests.test_report_content_contract` prints `FAILED (failures=5)` over
`Ran 170 tests`.

`references/committed-artifact-repair.md` step 1 governs exactly this shape: an unreadable form that
a still-safe, more permissive grammar could legitimately learn is a **reader gap** — teach the
checker, never the artifact. A bare full 40-character SHA on the declared commit line is unambiguous
and safe to admit.

#### Reading at guide time

Copied verbatim from the source finding's `## Expected effects` row:

- **Observable:** the failure count of the report-content contract module over the committed corpus
- **Read how:** From the repository root, with the pinned venv first on `PATH` and `PYTHONPATH` unset, run `python3 -m unittest tests.test_report_content_contract 2>&1 &#124; tail -3` and record the final summary line.
- **Value at emission:** `FAILED (failures=5)` after `Ran 170 tests`

#### What to do

1. Widen `report_result_commit`'s pattern to accept the declared commit either backticked or bare,
   keeping everything else about the match identical.
2. Keep the single-match strictness exactly as it is: still exactly one declared commit per report,
   still a full 40 lowercase hex characters, still matched only at the start of a visible line with
   the existing label prefix. Admit no short SHA, no second commit line, and no SHA lifted from
   prose or from a table cell.
3. Before changing anything, run the module and record which of the five failures this card can
   close. Failures that belong to a different rule are **not** this card's to silence — name them in
   the implementation report instead.
4. Add a test for each newly admitted shape and, just as importantly, for each shape that must still
   be refused. A widening with no refusal test is how the next gap ships.

Follow the pattern in: the existing `GUARD._visible_lines` usage in the same function, which already
supplies the quoted-block masking this match depends on.

#### Scope

- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The source reading's final summary line no longer reports the two failures caused by the bare
      commit shape; record the exact new summary line whatever it is.
- [ ] A bare full-SHA declared commit is accepted for both the `implementation` and `verification`
      roles; a backticked one still is.
- [ ] A short SHA, a second declared commit line, a SHA inside prose, and a SHA inside a fenced or
      quoted block are each still refused, with a test per case.
- [ ] No committed lifecycle artifact is edited, renamed or deleted by this card.
- [ ] Any of the five failures this card does not close is named in the implementation report with
      the rule it belongs to; none is silenced.
- [ ] Existing tests pass; Ruff format, Ruff check and mypy pass.

#### Edge cases

- A report carrying **both** a backticked and a bare declared commit line has two matches and is
  still refused by the existing single-match rule.
- A 39- or 41-character hex run is not a match in either form.
- An uppercase hex SHA is not admitted; the corpus convention is lowercase.
- A bare SHA followed by an em-dash and a commit subject — the exact committed shape — is admitted,
  and the trailing prose is not captured.

#### Test scenarios

- **Unit:** each admitted and each refused shape has its own case. Mutation: drop the bare
  alternative from the pattern; the bare-shape acceptance tests must redden.
- **Integration:** the module run over the real committed corpus loses exactly the two bare-commit
  failures and no others. Mutation: relax the single-match rule as well; the two-declared-commits
  refusal test must redden.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-03: Publish the commit shape the reader accepts

**Source:** `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-01`
**Severity/Priority:** ❌ critical
**Workstream:** C — report templates
**Wave:** 1
**Reasoning tier:** standard

#### Context

`impl-verify/SKILL.md:321` publishes `- **Commit:** {SHA} — {message}` and
`start-impl/SKILL.md:315` publishes `- **Result commit:** {SHA, or \`uncommitted\` with reason}`.
Neither shows the SHA backticked, while `report_result_commit` requires backticks and the
established corpus uses them — the v11–v12 backlog verify reports all carry
`- **Commit:** ` + a backticked SHA.

An author following either template verbatim therefore produces a report its own reader refuses.
Two consecutive rounds of this cycle did exactly that, hours apart, which is what makes this a
template defect rather than two authoring mistakes.

`IMPL-02` makes the reader accept the bare form so the already-committed corpus can go green. This
card is the other half: it stops new reports being written in a shape that only survives because the
reader was widened for artifacts that could not be fixed.

#### Reading at guide time

Copied verbatim from the source finding's `## Expected effects` row:

- **Observable:** whether each published report template shows the backticked full-SHA form its reader requires
- **Read how:** From the repository root run `python3 -c 'import json,pathlib,re;t=pathlib.Path("impl-verify/SKILL.md").read_text(encoding="utf-8");s=pathlib.Path("start-impl/SKILL.md").read_text(encoding="utf-8");print(json.dumps({"impl_verify_commit_backticked":bool(re.search(r"^- \*\*Commit:\*\* `\{SHA\}",t,re.M)),"start_impl_result_commit_backticked":bool(re.search(r"\*\*Result commit:\*\* `",s))},sort_keys=True))'` and record the printed object.
- **Value at emission:** `{"impl_verify_commit_backticked": false, "start_impl_result_commit_backticked": false}`

#### What to do

1. Correct both template lines so the SHA placeholder is backticked, matching the corpus convention
   and the reader's primary form.
2. Change nothing else on those lines. `start-impl`'s `uncommitted` alternative must survive intact;
   it is a legal value and this card does not touch it.
3. Check whether any other skill publishes a declared-commit line — search rather than assume — and
   correct the class. If these two are the whole class, say so.
4. Re-run the skill payload budget and the skill behaviour contract afterwards: both files are
   budgeted and both are read by `tests/test_skill_behaviour.py`.

#### Scope

- Files: `impl-verify/SKILL.md`, `start-impl/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The source reading prints both booleans `true` at exit 0.
- [ ] `start-impl`'s `uncommitted` alternative is still published and still legal.
- [ ] Any other skill publishing a declared-commit line is corrected too, or the search is recorded
      as finding none.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and no recorded exemption goes stale.
- [ ] `tests/test_skill_behaviour.py` passes, including its context-budget assertions.
- [ ] Existing tests pass.

#### Edge cases

- The two files are budgeted artifacts; adding two backtick pairs must not cross a byte target, and
  if it does, that is a real finding rather than something to absorb silently.
- `impl-verify`'s template line sits inside a fenced report template, so the backticks must not
  terminate or corrupt the surrounding fence.
- A template that shows a placeholder rather than a literal SHA must still read as a placeholder
  after the change.

#### Test scenarios

- **Unit:** the source reading returns both booleans true. Mutation: remove either backtick pair;
  the corresponding boolean must go false.
- **Integration:** the skill payload budget and the skill behaviour contract both still pass.
  Mutation: none required beyond the above — these are guard reruns, not new claims.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## New patterns this guide introduces

None. All three cards restore agreement between surfaces that already exist.

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`. The
three cards own disjoint files — the phase contract and its tests, the report-content contract
module, and the two skill templates — and none depends on another, so they compose into three
independent workstreams in one guide execution wave. All waves belong to this guide's initial
`/start-impl` attempt.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: delivery phase machine** — IMPL-01 — files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py` — complexity: M — reasoning: high
- **Agent 2 — Workstream B: report-content reader** — IMPL-02 — files: `tests/test_report_content_contract.py` — complexity: M — reasoning: high
- **Agent 3 — Workstream C: report templates** — IMPL-03 — files: `impl-verify/SKILL.md`, `start-impl/SKILL.md` — complexity: S — reasoning: standard

### Guide execution wave 2 (sequential) — Integration
- Integrate on one commit, then run the full Python block and the whole cross-language Node block,
  the exact lifecycle gate, and `tests/test_foreign_repo_gate.py`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1     | 3 | 3 | M | high (A, B), standard (C) | default | none |
| 2     | 1 sequential | integration | M | high | default | wave 1 |

No wave keeps a mixed bundle: each agent line resolves to exactly one tier and one start profile.

## Handoff
- Source: `docs/audits/merged-review-v4.md`
- Scope: `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md#OP-01`, `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-01`, `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-02`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md`
