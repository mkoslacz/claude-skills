# Implementation Guide — v12 critical convergence

**Toolkit version:** 7.1.0

- **Source:** `docs/audits/code-review-report-v12.md`
- **Generated:** 2026-08-07 10:01 CEST
- **Severity filter:** critical
- **Operator scope:** only `CR-01` through `CR-06`; all other open refs remain out of scope.

## Triage and convergence boundary

All six source findings clear the critical filter and receive cards. No rejection is proposed.

The three recurrence gates are explicitly satisfied by the operator's instruction “no to je zrób”
in this conversation. That instruction authorizes another convergence attempt; it does not turn a
green suite into proof.

| Subject | Prior cycles that named it | Current direction |
|---|---|---|
| Fence / reader-visible lifecycle identity (`CR-01`) | v10 `CR-02`; v11 `CR-01`; the v12 guide `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-1`; parser-round verification findings | Preserve the current CommonMark-based repair, add the missing invisible-markup half, and independently prove both axes together. |
| Hollow guard success below a work-tree root (`CR-03`) | v10 `CR-20`; v11 `CR-07`; `…-20260805-1022.md#IMPL-2`; subsequent namespace/reach verification findings | Preserve the current prefix normalisation and prove it together with the new identity boundary. |
| Documented report template is inactive (`CR-05`) | v11 `CR-05`; `…-20260805-1022.md#IMPL-3`; its verification exposed only evidence gaps rather than a reverted template repair | Preserve the live eight-template handoff repair while hardening the adjacent CI-base assertion. |
| Manifest execution opt-in (`CR-04`) | v11 `CR-63`; the later package-script containment round protected only the package route | Apply one opt-in rule to both untrusted command routes. |
| CI base assignment class (`CR-06`) | v12's predecessor verification `IV-07` introduced an allowlist but the extractor saw only one spelling | Parse every assignment form in the guarded step and fail closed on unsupported syntax. |

The current tree already contains working code and tests for the `CR-01`, `CR-03`, and `CR-05`
repairs, but their earlier guide lacks a complete delivery chain. Their cards below are therefore
convergence cards: they preserve the existing code, extend only the still-missing invariant, and
produce new implementation and independent-verification evidence. Do not rewrite those repairs.

## Cards

### IMPL-1: One reader-visible identity boundary for lifecycle artifacts

**Source:** `docs/audits/code-review-report-v12.md#CR-01`
**Source:** `docs/audits/code-review-report-v12.md#CR-02`
**Source:** `docs/audits/code-review-report-v12.md#CR-03`
**Severity/Priority:** ❌ critical
**Workstream:** A — lifecycle parser and Git namespace
**Reasoning tier:** high

#### Context

`finding_guard.py` now delegates fence and HTML-block recognition to CommonMark and normalises
changed paths below a work-tree root. Do not replace those repairs with a new line parser. The
remaining `CR-02` hole is narrower: a reader-invisible inline HTML comment or struck-through
reference can still reach a lifecycle table's identity path.

#### What to do

1. Give every identity-producing path one reader-visible representation that masks HTML comments
   and Markdown strikethrough while preserving source-line positions. Keep block/fence decisions
   owned by the current CommonMark parser.
2. Apply it before parsing Findings, decisions, card results, verifications, effects, and Handoff;
   reuse it for naming-cell residue rather than maintaining two masking rules.
3. Preserve and re-measure the existing CommonMark multi-token fence and subdirectory-root
   behaviour. Do not simplify away `_worktree_prefix`, `--no-relative`, or the parser oracle.
4. Add focused tests for a hidden decision, a hidden card verification, a struck-through decision
   ref, a multi-token fence, and a changed lifecycle artifact under a subdirectory root. Each must
   prove an unsafe input fails loud or remains open, with a positive visible control.

#### Scope

- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`
- Dependencies: none

#### Definition of Done

- [ ] No reader-invisible comment or strikethrough can create or close lifecycle identity.
- [ ] A CommonMark multi-token fence still contributes no live lifecycle row.
- [ ] `check --root <subdirectory> --base HEAD` reaches changed artifacts and rejects a missing
  Handoff or unlicensed downgrade exactly as the root invocation does.
- [ ] Existing parser and Git-boundary tests remain green; no local fence recogniser is reintroduced.
- [ ] A byte-exact isolated revert probe removes the new masking invariant and reddens only its
  named contract-test set; the integrator records the set difference.

#### Edge cases

- Preserve newline count and original line locations while masking multi-line comments.
- A legitimate visible ref beside a comment or strike span must retain its identity.
- HTML blocks and code blocks remain quoted through CommonMark, not through a second heuristic.

#### Test scenarios

- **Unit:** mask single- and multi-line invisible constructs without moving later line numbers.
- **Integration:** materialise decision and verification artifacts with hidden rows; `open` must
  retain the source finding and `check` must not claim the hidden closure.

#### Dependencies

- Blocked by: none
- Blocks: fresh verification

### IMPL-2: Require explicit execution opt-in for every prototype-owned preview command

**Source:** `docs/audits/code-review-report-v12.md#CR-04`
**Severity/Priority:** ❌ critical
**Workstream:** B — prototype refresh execution boundary
**Reasoning tier:** standard

#### Context

The packaged `package.json` route already carries the execution opt-in marker. The equivalent
`prototype.json` route returns a plan without it, so it runs a contained but untrusted script
without an invocation-level approval.

#### What to do

1. Make the manifest-derived plan carry the same opt-in requirement as the packaged route; leave
   containment, interpreter pinning, timeout validation and the single execution site intact.
2. Extend the hermetic refresh tests: a manifest-declared script must not run without the flag or
   environment opt-in, and must run when either authorised route grants it.
3. Keep reporting explicit: a skipped plan identifies its manifest source and requires opt-in;
   an opted-in run identifies the command that ran.

#### Scope

- Files: `design-prototype/tools/refresh.js`, `design-prototype/tools/test/refresh/refresh-manifest-execution.test.js`
- Dependencies: none

#### Definition of Done

- [ ] A `prototype.json` preview command cannot execute without per-run operator opt-in.
- [ ] Both manifest and packaged project-script routes share one opt-in invariant.
- [ ] Valid contained manifest commands execute only with the documented flag or environment opt-in.
- [ ] The focused Node suite and full Node suite pass.
- [ ] An isolated byte-exact revert probe removes the manifest plan's opt-in marker and reddens
  only the named no-opt-in contract test set.

#### Edge cases

- No preview declaration remains an ordinary skip.
- Malformed, outside-root, wrong-interpreter, and timeout-invalid declarations still refuse before
  execution rather than becoming opt-in prompts.

#### Test scenarios

- **Unit:** inspect the plan emitted from a valid manifest.
- **Integration:** a marker-writing manifest script stays absent without approval and appears only
  with each approved invocation route.

#### Dependencies

- Blocked by: none
- Blocks: fresh verification

### IMPL-3: Make the CI base guard reject every unapproved assignment spelling

**Source:** `docs/audits/code-review-report-v12.md#CR-05`
**Source:** `docs/audits/code-review-report-v12.md#CR-06`
**Severity/Priority:** ❌ critical
**Workstream:** C — documented-template and CI contract
**Reasoning tier:** high

#### Context

The report-template repair for `CR-05` is already live: all eight formerly inactive templates
carry their own five-field Handoff and the materialisation tests read the real bytes. Preserve it.
The adjacent `CR-06` test still recognises only a bare, double-quoted `base=` spelling, so an
unquoted, single-quoted, command-substituted, or comment-suffixed narrowing can escape its scan.

#### What to do

1. Replace the narrow assignment extractor with a deliberately bounded parser for the guard-base
   workflow step. It must recognise every physical `base=` assignment form the shell can execute
   in that step, reject every non-approved value, and reject an unparseable assignment rather than
   silently omitting it.
2. Keep the approved step semantics exact: initialization, pull-request base, push `before`, and
   merge base remain the only acceptable assignments.
3. Add mutation-style fixtures for the four measured bypass spellings plus an unsupported-shell
   shape. Each must redden `test_ci_runs_the_lossless_guard`.
4. Re-measure the existing `CR-05` template property through the real materialisation path; do not
   re-add a synthesized Handoff fallback or edit a template that already passes it.

#### Scope

- Files: `tests/test_lightweight_contract.py`
- Reads: `.github/workflows/tests.yml`, all findings-emitting `*/SKILL.md`
- Dependencies: none

#### Definition of Done

- [ ] Every effective `base=` assignment in the target workflow step is extracted or causes a
  test failure; none can disappear from inspection.
- [ ] All four known narrowing spellings and an unparseable assignment redden the CI guard test.
- [ ] The four approved live assignments remain accepted.
- [ ] All findings-emitting report templates remain active with a complete Handoff when materialised.
- [ ] An isolated byte-exact revert probe restores the narrow extractor and reddens only the
  named CI-base guard contract test set.

#### Edge cases

- Do not execute shell text while parsing it.
- A comment, quote type, or command substitution cannot turn an unapproved assignment invisible.
- The test must derive its subject from the named workflow step, not a duplicated fixture.

#### Test scenarios

- **Unit:** every allowed assignment spelling in the live workflow is accepted.
- **Mutation:** inject unquoted, single-quoted, substitution, and comment-suffixed narrowing into
  the step; each fails before any lifecycle guard is treated as protected.

#### Dependencies

- Blocked by: none
- Blocks: fresh verification

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Reader-visible identity normalisation | IMPL-1 | `references/finding_guard.py` | lifecycle rows, Handoff, scope, decisions, results, verification |
| Fail-closed shell-assignment extraction | IMPL-3 | `tests/test_lightweight_contract.py` | CI guard-base contract |

## Execution plan

Runtime and workspace mode are resolved at execution time by `references/runtime-execution.md`.
All workstreams have disjoint owned paths.

### Round 1 — `standard`

- **Agent 1 — Workstream B: prototype refresh execution boundary** — IMPL-2 — files:
  `design-prototype/tools/refresh.js`, `design-prototype/tools/test/refresh/refresh-manifest-execution.test.js` — complexity: S — reasoning: standard

### Round 2 — `high` (parallel; after Round 1)

- **Agent 2 — Workstream A: lifecycle parser and Git namespace** — IMPL-1 — files:
  `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: L — reasoning: high
- **Agent 3 — Workstream C: documented-template and CI contract** — IMPL-3 — files:
  `tests/test_lightweight_contract.py` — complexity: M — reasoning: high

### Round 3 — integration

- The integrator runs every revert probe serially in a fresh `git clone --local`, writes exact
  payloads and only set differences to the implementation report, stages round artifacts, and
  runs the full Python and Node gates.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---:|---|---|---|---|
| 1 | 1 | IMPL-2 | S | standard | none |
| 2 | 2 | IMPL-1, IMPL-3 | L / M | high | Round 1 |
| 3 | 1 | integration | L | high | Rounds 1–2 |

## Handoff

- Source: `docs/audits/code-review-report-v12.md`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md`
- Scope: `docs/audits/code-review-report-v12.md#{CR-01,CR-02,CR-03,CR-04,CR-05,CR-06}`
- State: `planned`
- Evidence: `0a5aab3`; current targeted tests show the inherited CR-01/CR-03/CR-05 repairs are live, while CR-02/CR-04/CR-06 still have their measured holes
- Next: `/start-impl docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md`
