# Implementation Guide — discharge routes the committed corpus needs

**Toolkit version:** 12.0.1
**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md`
**Generated:** 2026-08-31 21:18:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md`
**Parent cycle:** none — standalone goal

## Scope and triage

Four target findings from `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md`,
all at or above the `medium` floor, all becoming cards. None is proposed for rejection; none is `landed`.

`IV-01` and `IV-02` share one root cause and one remediation — a contract that refuses a
**committed, immutable** artifact and offers no discharge route — so they are one card with two
`**Source:**` refs. `IV-04` is a separate defect in the same file, and `IV-03` lives in a different
module.

`references/committed-artifact-repair.md` step 1 governs `IV-01`, `IV-02` and `IV-04` directly: an
unreadable shape a still-safe, more permissive grammar could legitimately learn is a **reader gap** —
teach the checker, never the artifact. Every artifact named by these findings is committed and must
not be edited, renamed, or deleted by any card here.

### Cycle count per subject

| Finding | Subject | Prior cycles | Gate |
|---|---|---|---|
| `IV-01`, `IV-02` | discharge route for a committed non-conformant lifecycle report | 1 — the report-commit-grammar repair widened the *declared-commit* reader; these are different rules in the same module | no gate |
| `IV-03` | probe-runner test enumeration | 0 | no gate |
| `IV-04` | blocked-form branch selection | 0 | no gate |

---

### IMPL-01: Give the report-content contract a discharge route for committed artifacts

**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-02`
**Severity/Priority:** ❌ critical
**Workstream:** A — report-content contract
**Wave:** 1
**Reasoning tier:** high

#### Context

Two rules in `tests/test_report_content_contract.py` fail permanently on artifacts that cannot be
repaired. `ChainHeadInImplementationReportsTests` (`:2818`, `:2882`) names
`…-iv-guide-20260831-0002-impl-report-20260831-1016.md`, whose chain-head line points at a
verification report of a *different* guide. `DirectProtectedAdmissionInVerificationReportsTests`
(`:7492`) names `…-impl-guide-20260830-1406-verify-report-20260830-2318.md`, which carries neither a
valid direct receipt nor the narrow pre-admission blocked form.

Both are committed lifecycle artifacts and therefore immutable. Neither can ever be brought into
conformance, so both failures stand in the repository's **first published gate** for every future
round — and a red regression is what the Goal doc's own guardrail treats as a stop condition.

The second one is worth stating precisely, because it changes what "defect" means here: that report
is non-conformant **because the producer defect `IMPL-01` of the previous round fixed made a valid
record unobtainable when it was written.** The author could not have complied. That is the textbook
case for a reader-side discharge rather than a finding against the author.

#### Reading at guide time

Copied verbatim from the source finding's `## Expected effects` rows:

`docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-01`

- **Observable:** the failure count of the two chain-head tests in the repository's first published gate
- **Read how:** From the repository root, with the pinned venv first on `PATH` and `PYTHONPATH` unset, run `python3 -m unittest tests.test_report_content_contract.ChainHeadInImplementationReportsTests > /tmp/iv01.log 2>&1; echo "status=$?"; tail -3 /tmp/iv01.log` and record the printed failure count and status.
- **Value at emission:** 2 failures, `status=1` — `test_no_post_rule_report_violates_the_chain_head_rule` and `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing`, both naming `…-iv-guide-20260831-0002-impl-report-20260831-1016.md`

`docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-02`

- **Observable:** the failure count of the direct protected-admission corpus test
- **Read how:** From the repository root, with the pinned venv first on `PATH` and `PYTHONPATH` unset, run `python3 -m unittest tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests > /tmp/iv02.log 2>&1; echo "status=$?"; tail -3 /tmp/iv02.log` and record the printed failure count and status.
- **Value at emission:** 1 failure, `status=1` — `test_every_post_rule_verification_report_has_one_valid_direct_record` naming `…-impl-guide-20260830-1406-verify-report-20260830-2318.md`

#### What to do

1. Give both rules an explicit, narrow discharge route for an artifact that is **committed before a
   named cutoff and cannot be repaired**. Follow whatever mechanism the module already uses to
   separate its pre-rule corpus from its post-rule corpus — read
   `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` first, because it exists to prove
   that separation is load-bearing and your change must keep it that way.
2. The discharge must be **enumerated, not inferred**: name the exact artifacts being discharged and
   why each one could not comply, so a future non-conformant report is still caught. A blanket
   "ignore anything old" is the failure mode to avoid, and the load-bearing test above is what will
   catch you if you write one.
3. Do not edit, rename or delete any committed artifact. Do not weaken either rule for artifacts
   written after the cutoff — a new report violating the chain-head rule must still fail.
4. Record, in code or comment beside the discharge, the measurement that justified it: for the
   verification report, that a valid record was unobtainable at authoring time.

Follow the pattern in: the module's own pre-rule/post-rule corpus split, and
`references/committed-artifact-repair.md` step 1.

#### Scope

- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `IV-01`'s reading prints `status=0` with 0 failures for the chain-head tests.
- [ ] `IV-02`'s reading prints `status=0` with 0 failures for the direct-admission corpus test.
- [ ] A newly authored report violating either rule still fails, proven by a test that constructs one.
- [ ] `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` still passes and still proves
      the corpus split is load-bearing.
- [ ] No committed lifecycle artifact is edited, renamed or deleted.
- [ ] The discharge names its artifacts explicitly; no blanket age- or path-based exemption.
- [ ] Ruff format, Ruff check and mypy pass.

#### Edge cases

- A post-cutoff report violating the chain-head rule fails exactly as before.
- A post-cutoff verification report with a malformed admission record fails exactly as before.
- The discharge list is exact: an artifact not on it gets no exemption, whatever its date.
- Removing any entry from the discharge list reddens the corresponding rule again — that is the test
  that proves the list is doing the work rather than a widened predicate.

#### Test scenarios

- **Unit:** each discharged artifact is named and each rule passes over the current corpus.
  Mutation: delete a discharge entry; the corresponding corpus test must redden.
- **Integration:** a synthesised post-cutoff report violating each rule still fails. Mutation: widen
  the discharge to cover it; that synthesised-report test must redden.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-02: Select the blocked form by structure, not by a substring anywhere in the text

**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — report-content contract
**Wave:** 1
**Reasoning tier:** high

#### Context

`verification_admission_report_errors` (`tests/test_report_content_contract.py:7274`) decides whether
a report is in the canonical `pre-admission-blocked-v1` form by testing whether the marker literal
appears **anywhere in the whole text**. A report that merely *discusses* the blocked disposition in
prose — which any report explaining why it did **not** block will do — is reclassified into that
branch, fails roughly 21 assertions for the wrong reason, and its perfectly valid direct record is
never read at all.

This is not hypothetical: it fired on the very report that emitted `IV-04`. Its staged re-run named
the report, the author traced it to three innocent prose mentions, and had to reword them to get a
green. The next author will pay the same tax without knowing why.

#### Reading at guide time

Copied verbatim from the source finding's `## Expected effects` row:

- **Observable:** whether inserting the blocked-form marker literal into ordinary prose flips a valid direct-record report into the blocked branch
- **Read how:** From the repository root, with the pinned venv first on `PATH` and `PYTHONPATH` unset, run `python3 -c "import sys;sys.path.insert(0,'.');import pathlib;import tests.test_report_content_contract as M;t=pathlib.Path('docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md').read_text(encoding='utf-8');probe=t.replace('narrow pre-admission blocked form','narrow '+M.PRE_ADMISSION_BLOCKED_MARKER+' form',1);print('clean',len(M.verification_admission_report_errors(t)),'probed',len(M.verification_admission_report_errors(probe)))"` and record both printed counts.
- **Value at emission:** `clean 0 probed 21` — the same bytes, one prose word changed, and a report with a valid direct record is judged as a malformed blocked report

#### What to do

1. Select the blocked branch on **structure**, not on a substring: the canonical form is defined by
   its exact field lines in the report's own admission section, not by the literal appearing
   somewhere in a sentence. Read `references/runtime-execution.md`'s
   `### Pre-admission blocked disposition` for the exact shape before choosing the predicate.
2. Keep every existing rejection: a genuinely blocked report must still be recognised, and a
   malformed one must still fail. The change narrows *where* the marker counts, never *whether* it does.
3. Add a test with the marker in ordinary prose alongside a valid direct record, asserting the report
   reads under the direct-record branch and passes.

Follow the pattern in: `GUARD._visible_lines` and the module's other section-scoped parsers, which
already avoid whole-text matching for exactly this reason.

#### Scope

- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `IV-04`'s reading prints the same error count for the file and its one-word-changed copy.
- [ ] A report carrying the marker only in prose, with a valid direct record, passes.
- [ ] A genuinely blocked report in the canonical form is still recognised and still validated.
- [ ] A malformed blocked report still fails.
- [ ] Ruff format, Ruff check and mypy pass.

#### Edge cases

- The marker inside a fenced block or a quoted line does not select the branch.
- The marker as an exact field line in the admission section does select it.
- A report with both a valid direct record and a canonical blocked field set is still an error —
  the two forms are exclusive and must remain so.

#### Test scenarios

- **Unit:** prose mention vs. canonical field line select different branches. Mutation: revert to
  whole-text matching; the prose test must redden.
- **Integration:** the committed report that emitted `IV-04` reads under the direct-record branch.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-03: Let a probe spec name a Node test identity

**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — probe runner
**Wave:** 1
**Reasoning tier:** high

#### Context

`tools/probe_runner.py::test_inventory` (`:1039`) enumerates only Python `test_*` methods under
`root/tests`. Any probe spec whose `predicted_reddened_tests` names a Node test is therefore refused
before allocation with `predicted-test-unknown`.

The consequence, measured rather than argued: **none of this repository's 371 Node assertions can
carry a falsifiability sample.** A verifier walking a card whose scope is Node code cannot mutate and
measure it through the sole generic managed-probe CLI, and must fall back to mutating an adjacent
Markdown file — which is what the round-3 verifier had to do for `IMPL-03`, and it said so.

#### Reading at guide time

Copied verbatim from the source finding's `## Expected effects` row:

- **Observable:** whether the managed-probe CLI admits a spec whose predicted reddened test is a Node test identity
- **Read how:** From the repository root write `probe-specs-eff/node.json` containing `{"probes":[{"probe_id":"PROBE-NODE","target_path":"design-prototype/tools/quality/run-node-tests.js","payload_old":"const NODE_TEST_BUDGET_MS = 1_200_000;","payload_new":"const NODE_TEST_BUDGET_MS = 3_000;","command":"node --test design-prototype/tools/test/quality/executable-quality.test.js","predicted_reddened_tests":["the outer bound stops a run that outlives its budget and names the budget"]}]}`, then run `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref $(git rev-parse HEAD) --owner verifier:eff-node --spec probe-specs-eff/node.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --json; echo "status=$?"`, record the printed `error` value and status, then delete `probe-specs-eff/`.
- **Value at emission:** `status=1` with `error` = `managed checkout capacity admission refused: estimate-unavailable:invalid probe semantics before allocation: PROBE-NODE: predicted-test-unknown: … names no test defined under tests/`; nothing was allocated

#### What to do

1. Extend the inventory so a Node test identity declared in this repository is enumerable alongside
   the Python ones. Derive it from the test files themselves — do not hard-code a list, and do not
   execute the Node suite to discover names.
2. Keep the refusal for a genuinely unknown identity. The point is to stop refusing real Node tests,
   not to stop refusing typos; `predicted-test-unknown` must still fire for a name that exists
   nowhere.
3. Keep the Python inventory behaviour byte-identical. This is additive.
4. Prove the round-3 gap is closed: the exact spec that was refused must now be admitted, and its
   probe must run.

Follow the pattern in: the existing Python enumeration in the same function, and
`design-prototype/tools/test/quality/executable-quality.test.js` for how a Node test identity is
actually declared.

#### Scope

- Files: `tools/probe_runner.py`, `tests/test_probe_runner.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `IV-03`'s reading admits the spec instead of refusing it; record the exact new status and output.
- [ ] A spec naming a nonexistent test — Python or Node — is still refused `predicted-test-unknown`.
- [ ] Python inventory behaviour is unchanged, proven by the existing tests still passing untouched.
- [ ] The `tools/*` coverage floor of 83% still holds.
- [ ] Ruff format, Ruff check and mypy pass.

#### Edge cases

- A Node identity that exists is admitted; one that does not is refused with the same error.
- Enumeration does not execute the Node suite, so it costs no Node runtime.
- A repository with no Node tests at all still enumerates its Python tests and refuses unknown names.

#### Test scenarios

- **Unit:** a real Node identity is enumerable; a fabricated one is not. Mutation: drop the Node arm;
  the real-identity test must redden.
- **Integration:** the round-3 refused spec is admitted and its probe runs.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Enumerated discharge for committed non-conformant artifacts | IMPL-01 | `tests/test_report_content_contract.py` | every future round's first published gate |

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
`IMPL-01` and `IMPL-02` both own `tests/test_report_content_contract.py`, so they are **one
workstream** and one agent runs them in order; `IMPL-03` owns different files entirely. Two
workstreams, one guide execution wave. All waves belong to this guide's initial `/start-impl`
attempt; no wave alone consumes or increments `delivery_round`.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: report-content contract** — IMPL-01, IMPL-02 — files: `tests/test_report_content_contract.py` — complexity: M — reasoning: high
- **Agent 2 — Workstream B: probe runner** — IMPL-03 — files: `tools/probe_runner.py`, `tests/test_probe_runner.py` — complexity: M — reasoning: high

### Guide execution wave 2 (sequential) — Integration
- Integrate on one commit, then run the full Python block and the whole cross-language Node block,
  the exact lifecycle gate, and `tests/test_foreign_repo_gate.py`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1     | 2 | 3 | M | high | default | none |
| 2     | 1 sequential | integration | M | high | default | wave 1 |

No wave keeps a mixed bundle: each agent line resolves to exactly one tier and one start profile.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md`
- Scope: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-03`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-04`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118.md`
