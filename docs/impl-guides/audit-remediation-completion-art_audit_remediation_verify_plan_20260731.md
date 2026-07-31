# Implementation Guide — audit remediation completion

- **Source:** `art_audit_remediation_verify_20260731`
- **Planning run / guide artifact:** `run_audit_remediation_completion_plan_20260731` / `art_audit_remediation_completion_plan_20260731`
- **Source ref:** `sha256:75dded76856bc2c58fdd86be28c34faaf0907efa835b9947dd7e90439529ed2d`

## Lineage and scope

The current independent verification resolved seven audit cards and leaves
three existing cases open: executable-quality coverage for `render.js`, the
bounded handoff validator, and executable dependency-audit CI policy. This
guide completes those exact cases. It neither reopens resolved work nor
inventes a replacement merge protocol.

## Workstream A — bounded validated handoff

**Attempt:** `attempt_audit_remediation_handoff_20260731`
**Hypothesis ID:** `hyp_a2b02b53efb61ee7` — `sha256:a2b02b53efb61ee72ce00d06a7ce76ae88896f62ed8adde5c601075002e81097`
**Hypothesis:** A bounded versioned handoff record validated against the real worker brief, ownership policy and protected commit will stop invalid workstream reports before merge coordination.
**Root cause digest:** `sha256:467785273236e64e5cac2a8cb02b95079abaec1d34c32d81e8d971e1d5797337`
**Root cause:** The historical final handoff validator never reached the current frontier, and later local-runner work overwrote its shared integration surface.

### IMPL-1: Restore the bounded handoff validator without replacing current policy

**Case ID:** `case_e14a7b859b6d91f8e21b3477`

1. Port the final bounded `start-impl/workstream-handoff/v1` contract from
   protected tag `impl-save/F-a00824c593558fbe0994dc7b5409c3741cdf230f`,
   reconciling it surgically with current dispatcher, local-ready and evidence
   contract behaviour; never restore whole old files blindly.
2. Bind the real guide identity and canonical external worker-brief bytes in
   `attempt_dispatch`; reject caller-provided guide identity and do not weaken
   existing attempt evidence binding.
3. Restore the read-only handoff CLI and its deterministic fixture matrix:
   malformed, stale, unknown-card, undeclared/out-of-scope, collision,
   missing-evidence, allowed/forbidden build-import restoration and protected
   commit conditions. It must derive changed files from Git, not accept them
   from a caller.
4. Place the required gate before ancestry/cherry-pick coordination in the
   shared procedure. Preserve `BASE_OK`, current ownership policy, graph
   isolation, existing tags and local-ready semantics.

**Scope:** `start-impl/tools/execution_contract.py`,
`start-impl/tools/workstream_handoff.py`, `start-impl/tools/attempt_dispatch.py`,
`start-impl/tools/worker_brief.py`, worker-brief fixtures/references,
`start-impl/SKILL.md`, and focused contract tests only.

**Definition of Done:**

- [ ] Versioned record validates guide/card IDs, base proof, owned and
      cross-file scope, ownership result, evidence and exclusions before
      coordination, with field-level retry diagnostics and no silent repair.
- [ ] The real dispatcher produces canonical guide-bound brief bytes; the
      CLI checks the protected full commit tag against the main repository
      without merge, graph write or tag write.
- [ ] Deterministic unit and real-Git fixtures cover every original DoD
      refusal plus accepted path; skill contract, Python checks and V4 lint
      pass.

## Workstream B — renderer executable-quality proof

**Attempt:** `attempt_audit_remediation_renderer_quality_20260731`
**Hypothesis ID:** `hyp_8634579e8aef0eb4` — `sha256:8634579e8aef0eb4c55c6add27dc4053a13a20e71051a73ded7a008cdada6889`
**Hypothesis:** An importable render seam with hermetic fixtures and a declared executable-quality ratchet will make the shipped renderer locally testable without browser, Firebase or network dependencies.
**Root cause digest:** `sha256:5fc11ea0ec9f1dba0399248c192be98f7fc0fbc36167e54dcdb46ef4d6d61d29`
**Root cause:** render.js executes CLI side effects at import time and is absent from the versioned executable-quality baseline.

### IMPL-2: Put `render.js` behind an executable-quality seam and ratchet

**Case ID:** `case_37b727a130acf90da45f57bf`

1. Split `render.js` into importable `main(argv, overrides)` and
   `renderFrames(directory, frameIds, overrides)` surfaces while preserving
   the existing CLI under `require.main === module`.
2. Use injectable filesystem/path/log/environment seams; validate hostile frame
   IDs before I/O and cover successful conversion, escaped output, malformed
   JSON, traversal refusal and nonfatal image-link failure with no browser,
   Firebase or network.
3. Add `render.js` to the versioned executable-quality baseline and record the
   owner/ratchet rule. Derive the floor from real coverage, use a documented
   conservative Node ≥22-compatible margin, and explicitly leave first Node
   22 CI confirmation as CI evidence rather than claiming the local Node 25
   number is a CI fact.

**Scope:** `design-prototype/tools/render.js`, conversion executable-entry
tests, executable-quality baseline and the narrow quality README only.

**Definition of Done:**

- [ ] Public renderer paths have hermetic normal, hostile and cleanup coverage;
      import has no CLI side effect.
- [ ] The ratchet measures `render.js`, rejects missing/low scope and documents
      owner, source and conservative floor rule.
- [ ] Node tests, coverage, lint and formatting pass locally without real
      browser, Firebase or network.

## Workstream C — CI dependency-audit decision

**Attempt:** `attempt_audit_remediation_dependency_audit_20260731`
**Hypothesis ID:** `hyp_2fc631fd47c8f6bd` — `sha256:2fc631fd47c8f6bddbe6277ff0e54ce9f003ec59efb2c2f5a92ed24bf32b58f4`
**Hypothesis:** A CI audit step that saves raw and normalized evidence and lets the policy checker decide status will turn dependency advisories into an owned, reproducible decision.
**Root cause digest:** `sha256:714dd81446a16bdd1d0a0544be0905717e2c980e86ebbc59544ea1b015af5ec6`
**Root cause:** The repository has a policy checker but the workflow never invokes npm audit, retains normalized evidence or tests accepted exceptions.

### IMPL-3: Make dependency audit an evidenced CI policy gate

**Case ID:** `case_272b60f8dd01b11c5262b6ed`

1. After Workstream B integration, add a checker mode that writes deterministic
   normalized v1 evidence containing sorted advisory identity plus raw-byte
   digest/count before policy decision, preserving `AUDIT_UNAVAILABLE` for
   incomplete reports.
2. Add positive matching-exception coverage alongside clean, new, expired,
   unmatched, scope-mismatch and unavailable fixtures; test normalized bytes.
3. Add the real `npm audit --json` workflow step, feed its JSON to the checker,
   preserve raw + normalized evidence under `runner.temp`, and upload it with
   `actions/upload-artifact@v4` even on policy failure. The checker, not npm's
   advisory exit code, decides pass/fail.
4. Add a workflow contract test so this step cannot silently disappear. Do not
   manufacture an audit report, accepted exception or first remote result.

**Scope:** `check-npm-audit.js`, audit-policy tests/fixtures and workflow
contract test, `.github/workflows/tests.yml` only.

**Definition of Done:**

- [ ] A valid exact exception is accepted; every incomplete, expired,
      unmatched or new advisory deterministically fails.
- [ ] CI saves raw and normalized machine-readable evidence and uploads it on
      both pass and failure; workflow contract tests prove the command shape.
- [ ] First trusted CI output remains separately recorded operational evidence,
      never replaced by a local fabrication.

## Execution order

Run A and B independently. Integrate B, then start C. Integrate all resulting
protected commits in dependency order, take a current snapshot, run focused
and full gates, then use `impl-verify` against these three exact cases. The
first actual CI audit and Node 22 coverage run are external facts; local code
must prepare their evidence paths but never invent them.
