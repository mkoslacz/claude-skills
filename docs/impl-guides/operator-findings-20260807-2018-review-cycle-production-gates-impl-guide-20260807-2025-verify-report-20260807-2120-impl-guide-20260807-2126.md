# Implementation Guide — npm-audit provenance reconciliation

**Toolkit version:** 7.1.1
**Generated:** 2026-08-07 21:26:26 +0200
**Source:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md`
**Severity filter:** `critical` (1/1 finding selected)
**Target:** `design-prototype/tools` npm-audit evidence boundary

## Triage and subject recurrence

| Source | Decision | Prior subject cycles | Rationale |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md#IV-01` | card | 1 — IMPL-02 introduced the provenance schema but the fresh verifier found its semantic reconciliation incomplete | The original card is `partial`, and the new finding is a concrete, convergent gap in its checker. One focused repair card is warranted. |

No rejection is proposed. The `7.1.0`/`7.1.1` version-copy drift remains outside this source report and
is not a card in this guide.

### IMPL-01: Reconcile npm-audit observation with captured exit provenance

**Source:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md#IV-01`
**Severity/Priority:** critical
**Workstream:** A — audit observation reconciliation
**Reasoning tier:** high

#### Context

The v2 checker validates capture bytes and the syntax of the exit-status file, but it does not relate
that status to the parsed observation. A complete clean v2 report paired with status `1` is accepted
as clean. Conversely, the real npm 11 transport-outage envelope observed by the published command is
`{"message":"request to … failed, reason: …","error":{"summary":"","detail":""}}`; it is
bounded and canonical for that failure but is currently classified as invalid. Both cases violate the
fail-closed distinction between unavailable transport and contradictory evidence.

#### What to do

1. Add one explicit observation/status reconciliation boundary after parsing the captured canonical
   integer and before policy evaluation. A `clean` complete v2 report requires status `0`; a canonical
   unavailable response requires a nonzero status. Either contradiction must persist v2 normalized
   evidence as `invalid` and fail with `AUDIT_INVALID`.
2. Keep `vulnerable` separate from that binary rule. The published `npm audit` command may be
   configured with `audit-level`, which can legitimately make a vulnerable report exit `0`; status
   remains provenance rather than a policy verdict, and valid vulnerable reports must continue to
   reach the reviewed-exception policy.
3. Extend `canonicalUnavailableReport` with a bounded npm 11 transport shape: exact top-level
   `error,message` keys; a nonempty, single-line `message` in npm's `request to … failed, reason: …`
   form; and an `error` object with exactly string `detail,summary` keys. Preserve the prior canonical
   error-object shape. Do not accept arbitrary JSON containing an `error` property.
4. Preserve the existing evidence-first behavior: every contradiction or unavailable response writes
   normalized evidence with byte/digest capture metadata before it returns a stable error code; stderr
   content stays out of normalized JSON.
5. Add isolated fixtures and regression tests for the current npm 11 envelope and observation/status
   contradictions. Do not change CI workflow, policy exceptions, coverage baseline, or public command
   interface.

Follow the pattern in: `design-prototype/tools/quality/check-npm-audit.js` capture helpers and
`design-prototype/tools/test/quality/npm-audit-policy.test.js` byte-exact normalized-evidence cases.

#### Scope

- Files: `design-prototype/tools/quality/check-npm-audit.js`, `design-prototype/tools/test/quality/npm-audit-policy.test.js`
- New files: narrowly named fixtures under `design-prototype/tools/test/quality/fixtures/npm-audit/`
- Dependencies: none

#### Definition of Done

- [ ] A complete clean v2 report paired with canonical exit status `1` persists `observation:
  invalid` and exits `AUDIT_INVALID`; the matching status `0` remains clean.
- [ ] The bounded current npm 11 outage fixture paired with nonzero status persists `unavailable` and
  exits `AUDIT_UNAVAILABLE`; the same envelope with status `0` persists `invalid` and exits
  `AUDIT_INVALID`.
- [ ] A valid vulnerable report remains a `vulnerable` observation and reaches the existing policy
  for both a normal nonzero result and a zero result allowed by npm `audit-level` configuration.
- [ ] Existing legacy canonical unavailable, malformed, unsafe, and policy-invalid cases retain their
  stable classifications and evidence-first behavior.
- [ ] Reverting status reconciliation or npm-11-envelope recognition independently reddens its named
  policy test.

#### Edge cases

- A syntactically canonical integer is not automatically trustworthy; it must be coherent with the
  observation it accompanies.
- A bounded npm 11 envelope must reject extra top-level or nested fields, multiline/NUL-bearing
  messages, and arbitrary string `error` values.
- The exception policy continues to decide vulnerability approval; observation reconciliation must not
  turn `audit-level` configuration into a false invalid verdict.
- No normalized evidence may include raw stderr or the outage message itself.

#### Test scenarios

- **Unit:** clean+`1`, clean+`0`, npm11-unavailable+`1`, npm11-unavailable+`0`, valid
  vulnerable+`1`, valid vulnerable+`0`, legacy unavailable, malformed/unsafe captures, and invalid
  policy.
- **Integration:** `cd design-prototype/tools && node --test test/quality/npm-audit-policy.test.js`,
  then `npm run test` and `PATH=/opt/homebrew/opt/node@22/bin:$PATH npm run test:coverage`.

#### Dependencies

- Blocked by: none
- Blocks: re-measurement of the original production-gates guide

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Observation/status reconciliation | IMPL-01 | `quality/check-npm-audit.js` | retained audit evidence and CI diagnosis |

## Execution plan

Runtime and workspace mode: resolve against the live session per `references/runtime-execution.md`.
This Codex session has a shared working directory, so the implementing agent owns only the paths
above, reports `git rev-parse HEAD` equal to `7c035878d80381a5aba1cdc854fd5a4e2cb56a97`, and does
not commit, stage, stash, checkout, branch, reset, or write outside its assignment.

### Round 1 — `high`

- **Agent 1 — Workstream A: audit observation reconciliation** — IMPL-01 — files:
  `design-prototype/tools/quality/check-npm-audit.js`,
  `design-prototype/tools/test/quality/npm-audit-policy.test.js`, and isolated npm-audit fixtures —
  complexity: M — reasoning: high

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---:|---|---|---|---|
| 1 | 1 | IMPL-01 | M | high | none |

## Handoff

- Source: `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md`
- Scope: `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md#IV-01`
- State: `planned`
- Evidence: `7c035878d80381a5aba1cdc854fd5a4e2cb56a97`; independent clean+1 and npm 11 outage-envelope probes
- Next: `/start-impl docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126.md`
