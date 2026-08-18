# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-18 20:37:00
- **Branch:** main
- **Commit:** `1b66985fc7f04340a83ba4dec0cbafbec383976f` — docs: record the checker-refs, dispatch and report-cell implementation
- **Impl guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-impl-report-20260818-2001.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-1443.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`
- **Source reports:** `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md`, `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md`, `docs/audits/operator-findings-20260818-1310-report-cell-class.md`, `docs/audits/operator-findings-20260818-1510-duplicate-full-suite-runs.md`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** verifier tier `high`, start profile `default`, model **Opus 5**; the
  live session exposed no effort value on the launch API's own scale, so the effort half is recorded
  as `not stated` and is deliberately not folded into the model half, which resolves independently
  to **Opus 5**. Final implementing rung read from the implementation report: waves 1 and 3 tier
  `standard` → model **Sonnet 5**, effort `xhigh`; wave 2 tier `high` → model **Opus 5**, effort
  `xhigh`. The verifier rung is therefore at least as strong as the strongest implementing rung and
  is never `economy` (`references/runtime-execution.md`).
- **Managed-probe capacity evidence:** limits `--max-live-owners 2`, `--max-managed-bytes 4000000000`,
  `--min-free-bytes 4000000000`; conservative estimate `17,252,352` allocated bytes by the method
  `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead`
  with `0` neutralized filters, `sparse checkout enabled=False` and `0` submodule entries; observed
  free bytes `16,182,902,784` before → `16,165,892,096` after; managed allocated bytes `0` before →
  `16,859,136` after allocation; live-owner concurrency `[]` before → `['verifier:impl-verify-20260818-2035']`
  during; `admitted: true`, no refusal on the admitted run. Two earlier attempts were refused before
  allocation and are recorded rather than hidden: `undeclared-green-prediction` (a probe predicting
  an empty reddened set must declare `green_control`) and `min-free-bytes-reserve` (a 20 GB reserve
  against 16.18 GB free).
- **Managed-probe owner closeout:** `verifier:impl-verify-20260818-2035` →
  `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`
  at `/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-7ef5419c2561eea145041cca153568aa`.
- **Source-integrity evidence:** measured after closeout, not asserted: `0` worktrees beyond the
  primary checkout (`git worktree list | tail -n +2 | wc -l`); `0` `impl-save` tags
  (`git tag -l 'impl-save/*' | wc -l`); `0` `worktree-wf` branches
  (`git branch --list 'worktree-wf_*' | wc -l`); `49` refs (`git for-each-ref | wc -l`); HEAD
  unmoved at `1b66985fc7f04340a83ba4dec0cbafbec383976f` (`git rev-parse HEAD`); no local or global
  Git configuration, hook, or object maintenance modified (`git config --local --list | shasum`
  `5e3c09aad0ccb0b678b69e6b36c920100a272f71`). Tracked working tree identical to HEAD
  (`git diff --stat HEAD` empty). **Index not exclusively this session's** — see
  `### Regressions` for the concurrent-session observation.
- **Final post-join global audit:** `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json`
  → rc 0 with `"managed_path_count":0`, `"managed_registered_count":0`, `"allocated_bytes":0`,
  `"violations":[]`, `"duplicate_owners":[]`, `"private_object_stores":[]`,
  `"registry_path_divergence":[]`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 7 |
| ✅ Implemented | 6 (86%) |
| ⚠️ Partial | 1 (14%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 43 |
| DoD points met | 42 (98%) |
| Tests required | 7 |
| Tests existing | 6 (86%) |
| Tests passing | Python 1019 / 1019; Node 306 / 306 executed (310 declared, 4 skipped) |
| Branch coverage (changed files) | `references/finding_guard.py` 93% (floor 91); `tools/*` 87% (floor 83); `references/scratch_workspace.py` 84% (floor 83); `references/review-cycle-phase-contract.py` 85% (floor 85) — all four rc 0 |
| Mutation score (changed files) | N/A — no mutation harness configured; non-inertness measured by revert probes |
| New findings (holistic audit) | 1 |

## Completion score: 93%

Calculate: (6 * 1.0 + 1 * 0.5) / (7 - 0) * 100 = 92.86%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-01` | verified | `98a5378`; independent fixture built by this verifier under a fresh Git root emits `Handoff Scope exact refs differ: Scope names docs/audits/src.md#OP-09, which no card **Source:** line does; card **Source:** lines name docs/audits/src.md#OP-02 (IMPL-02), which Scope omits` |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-02` | verified | `72777e8`; verifier's own corpus A/B over 590 artifacts is byte-identical (603 findings / 353 cards / 221 open / 0 errors both sides); all nine grammar branches re-measured directly, including both refusals |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03` | partial | `454a89f`; the reference and its pointer exist and the citation half is genuinely guarded (`VPROBE-01` match), but the "exists" and "named rule matches what the guard emits" halves of the DoD's checkability criterion are guarded by nothing — `VPROBE-02` is a 248-test `green-control` |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-04` | verified | `19d6bd6`; both precondition halves stated and each pinned on its own assertion with order asserted; the copied block closed by inversion with a non-vacuity assertion first; the fresh-verifier claim derived from `impl-verify/SKILL.md` and found verbatim in `start-impl/SKILL.md` |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-05` | verified | `311a6fe`; this verifier edited the live template on disk, read the named failure, and restored byte-identically; `VPROBE-03` match on the managed CLI |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-06` | verified | `60d5f0b`; the template-shaped cell narrates and the real measured cell measures, both re-derived by calling `_measures_category` directly on the two shapes |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-07` | verified | `6e14d05`; `grep -c 're-run the full test suite'` reads 0 in both skills, `grep -cE '\bunstage\b'` reads 1 in both, and the two paragraphs are byte-identical at 404 B (`cmp`) |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-impl-report-20260818-2001.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2037.md`
- Attempted set: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`
- Re-measured set: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}` — first pass, so the attempted set is the walked set and no card abstains
- Cumulative verified set: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#{IMPL-01,IMPL-02,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `VPROBE-01` | `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03` | `references/review-lifecycle.md` | the `When it is itself the defect, see …committed-artifact-repair.md.` pointer → removed | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 1b66985fc7f04340a83ba4dec0cbafbec383976f --owner verifier:impl-verify-20260818-2035 --spec verify-probe-spec.json --max-live-owners 2 --max-managed-bytes 4000000000 --min-free-bytes 4000000000 --timeout 1800 --json` | match | `test_every_reference_is_cited_by_an_active_instruction` (ran=39/39; baseline measured) |
| `VPROBE-02` | `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03` | `references/committed-artifact-repair.md` | the quoted immutability message `{path}: committed lifecycle artifact is immutable; write a new file` → `{path}: this artifact is frozen; open a ticket with the release manager` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 1b66985fc7f04340a83ba4dec0cbafbec383976f --owner verifier:impl-verify-20260818-2035 --spec verify-probe-spec.json --max-live-owners 2 --max-managed-bytes 4000000000 --min-free-bytes 4000000000 --timeout 1800 --json` | green-control | — |
| `VPROBE-03` | `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-05` | `start-impl/SKILL.md` | `## Summary` → `## Summary` plus one `- **Verifier smoke cell:**` bullet | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 1b66985fc7f04340a83ba4dec0cbafbec383976f --owner verifier:impl-verify-20260818-2035 --spec verify-probe-spec.json --max-live-owners 2 --max-managed-bytes 4000000000 --min-free-bytes 4000000000 --timeout 1800 --json` | match | `test_a_template_edit_adding_an_unclassified_cell_fails_named_and_not_by_sitting_beside`, `test_every_mandated_cell_carries_a_classification` (ran=45/45; baseline measured) |

`VPROBE-02` is a **declared green control**: its spec carries a `green_control` string, its reddened
set is empty by design, and the runner measured `ran=248/248` with a collected baseline. Staying
green is the evidence — it demonstrates that no test reads `references/committed-artifact-repair.md`'s
content, so the `IMPL-03` DoD clause "its named rule matches what the guard actually emits" is
guarded by nothing. `VPROBE-01` ran 39/39 and `VPROBE-03` 45/45, each with its baseline measured.

**One probe the managed runner cannot express, measured by hand and named as such.** Deleting
`references/committed-artifact-repair.md` while its citation stays is a file removal, not a
payload replacement, so no spec can carry it. Measured directly: `rm references/committed-artifact-repair.md`
→ `python3 -m unittest tests.test_lightweight_contract` → `Ran 39 tests … OK`, then restored and
`cmp`-verified byte-identical against a pre-mutation copy. The reddened set is **empty**: nothing
asserts the reference exists. `test_all_literal_markdown_references_exist` cannot see it because its
subject set is `ROOT.glob("*/SKILL.md")` and the only citation lives in `references/review-lifecycle.md`.

---

## Per-card verification

### IMPL-01 — Make the scope error name its cause ✅

**Status:** The mismatch message names the offending ref, the role that does or does not back it, and
the owning card ID, and prints set differences rather than two sorted lists.

**DoD checklist:**
- [x] Names the offending ref, the role, and the card ID; no two full sorted lists — measured on a
      fixture this verifier built under a fresh Git root: `docs/impl-guides/g.md: Handoff Scope exact
      refs differ: Scope names docs/audits/src.md#OP-09, which no card **Source:** line does; card
      **Source:** lines name docs/audits/src.md#OP-02 (IMPL-02), which Scope omits`, rc 1
- [x] Literal prefix `Handoff Scope exact refs differ:` survives — present in the measured output and
      at `references/finding_guard.py`'s `_scope_ref_mismatch` return
- [x] Role labels carry singular/plural explicitly — `roles` is a list of `(set, singular, plural)`
      triples; no `rstrip('s')` anywhere in the module
- [x] The test pinning the old literal is updated, not weakened — both
      `test_a_decision_report_scope_lists_every_decided_ref` and
      `test_scope_ref_mismatch_names_the_role_and_the_owning_card` assert a full exact message string,
      not a relaxed substring
- [x] Revert probe specified with a measured reddened set — `PROBE-A1` in the implementation report
- [x] `tests.test_finding_guard` green (209 tests, OK, 124 s, re-run independently by this verifier)

**Tests:** Unit ✅ — the two pinning tests exist and pass. **Architecture:** ✅ changes confined to
`references/finding_guard.py` and `tests/test_finding_guard.py`, the card's declared scope.

---

### IMPL-02 — Teach the checker the abbreviated card-source ref, with named refusals ✅

**Status:** All six mandated rules are implemented, and the corpus A/B holds under this verifier's own
independent re-run.

**DoD checklist:**
- [x] All six rules pinned per branch. Re-measured directly against the live module rather than read:
      the reported four-ref line → 4 refs; grouped antecedent plus continuation → 3; no antecedent →
      stays a bare ID; **two distinct antecedents → unresolved and refused by name** (`OP-03` stays
      bare and the problem reads ``` `#OP-03` abbreviates a ref, but 2 different report paths precede
      it on that line (docs/audits/a.md, docs/audits/b.md); name the exact `path#ID` ref ```);
      continuation before any path → unresolved; **the soft-wrapped `**Source:**` shape → fully
      resolved to three refs, never silently one**; the same token resolvable on one line and bare on
      another → refs carry the resolved one while `_bare_ids` still returns `{'IMPL-1','OP-02'}`;
      an unbackticked antecedent is not an antecedent
- [x] Corpus A/B proves `analyze()` unchanged — **re-run by this verifier, not cited**: the shipped
      module and the pre-card module at `98a5378` were each loaded against the current tree and their
      full analyses dumped (findings, cards, errors, open rows, and per-artifact findings, results,
      verifications, projections, decisions, effects, cards-with-sources, errors and Handoff). The two
      891,366-byte dumps are byte-identical; both read 603 findings / 353 cards / 221 open / 0 errors
      over 590 artifacts. The guide's 601/345/219 figures are its own emission-time values and the
      tree has grown since; the invariant the card asserts is the A/B identity, and that holds
- [x] The multi-guide `IV-nn` acceptance is pinned as a refusal —
      `test_a_cross_guide_downgrade_named_by_an_abbreviation_is_refused`, and `_naming_mentions` reads
      naming cells with `continuations=False` so an abbreviation there stays a bare ID
- [x] Revert probe specified with a measured reddened set — six of them, `PROBE-B1`…`PROBE-B6`
- [x] The five named test modules are green (covered by the single staged gate-block run below)

**Notes:** `_parse_outcomes` refuses a multi-card first cell, and refusals surface only at
`_parse_cards` (prefixed with the card ID) and `_validate_scope`, exactly as the card required.

---

### IMPL-03 — State what a project does when the committed artifact is the defect ⚠️

**Status:** The reference is written, cited and byte-budget-correct, and the fourth decision verb was
correctly withheld — but its checkability criterion is met in one of three parts.

**DoD checklist:**
- [x] The new reference states the case, what a project does, and what it must never do —
      `references/committed-artifact-repair.md` carries `## The case`, `## What immutability
      forecloses`, `## What a project does` and `## What a project must never do`
- [ ] **The handling is checkable** — **PARTIALLY MET**. Of the three things the DoD requires a test to
      pin:
      - *is cited* — **pinned**. `VPROBE-01` removed the pointer from `references/review-lifecycle.md`
        and reddened `test_every_reference_is_cited_by_an_active_instruction`.
      - *exists* — **not pinned**. Deleting the file while leaving the citation in place leaves
        `tests.test_lightweight_contract` green at 39/39. `test_all_literal_markdown_references_exist`
        reads only `ROOT.glob("*/SKILL.md")`, and no `SKILL.md` cites this reference, so the dangling
        citation is invisible to it.
      - *its named rule matches what the guard actually emits* — **not pinned**. `VPROBE-02` rewrote
        the reference's quoted immutability message into something the guard never emits and ran
        248 tests with an empty reddened set.
      The card's own text warned against exactly this: "A rule stated in prose that no code reads is
      the class this cycle exists to close — do not add another instance of it." The implementation
      report flags the deviation openly and refers it here; measured, it does not clear the DoD.
- [x] `references/review-lifecycle.md` grows by ≤ 109 B — the card added 79 B (18,893 → 18,972 B at
      `454a89f`); the file's whole-round growth is +82 B (18,890 → 18,972 B)
- [x] No fourth decision verb ships — `rejected`, `discharged`, `landed` remain the whole vocabulary;
      no `stranded` token exists anywhere in `references/`, `tests/` or a root instruction file
- [x] The three named test modules are green

**Tests:** ❌ the card wrote no new test. Two pre-existing generic contracts were offered in its
place; measured, they cover one third of what the DoD names.

**Architecture:** ✅ correct — the contract landed off the mandatory invocation path in a new
on-demand reference, which is the remedy CLAUDE.md ranks first.

---

### IMPL-04 — Prevent a wave dispatched against a base its worktrees do not carry ✅

**DoD checklist:**
- [x] Pre-dispatch verification and the authorised recovery are both stated and both pinned —
      `## Mandatory HEAD precondition` steps 1 and 3;
      `test_the_head_precondition_prescribes_pre_dispatch_verification_and_recovery` asserts exactly
      one matching step for each half **and** asserts the verification step precedes the recovery step
- [x] Whole suite forbidden by inversion, non-vacuity first — `agent_testing_instructions` derives
      every testing instruction from the copied block, two positive assertions run before the
      membership loop, and every derived instruction must be a member of
      `APPROVED_AGENT_TESTING_INSTRUCTIONS`. No phrase denylist
- [x] The imperative is actor-scoped — the copied step now reads "A wave agent runs only what its own
      modules and declared file scope reach … Solo, you are that integrator and still owe it", and the
      test requires the named section it points at to exist in the same file
- [x] A test asserts the two skills **agree** a fresh verifier measures the whole tree — the claim is
      *derived* from `impl-verify/SKILL.md` and required verbatim in `start-impl/SKILL.md`. Measured
      live: the derived claim is `the full test suite, the full quality-gate block, and the holistic
      regression audit run whole, every time` (3 commas, past the anti-fragment guard) and it is
      present verbatim in `start-impl/SKILL.md`
- [x] No literal test count in any assertion over a computed subject set
- [x] `references/runtime-execution.md` grew 19,312 → 19,711 B = **+399 B**, inside the 552 B allowance
- [x] `start-impl/SKILL.md` is 29,856 B, under the 30,000 B target, with no `TARGET_EXEMPTIONS` entry
      needed
- [x] Revert probes specified with measured reddened sets — `PROBE-D1`…`PROBE-D3`
- [x] The three named test modules are green

---

### IMPL-05 — Derive the report's measurable cells as a set, and fail closed on an unclassified one ✅

**Status:** The guard derives its subject set from the live template, and a real template edit fails
by name. This verifier performed that edit on the file itself rather than reading the claim.

**DoD checklist:**
- [x] Line-anchored reader — `mandated_summary_cell_names` reads `section_body(text, "## Summary")`,
      which resolves the heading with `lines.index`, not `str.index`
- [x] **An unclassified cell is a named failure, demonstrated by adding a bullet to the template** —
      done here, on `start-impl/SKILL.md` on disk. The message read: `start-impl/SKILL.md's
      implementation-report template mandates a `## Summary` cell with no measurable/narrative
      classification: ['Verifier smoke cell']. Add it to CELL_CLASSIFICATION in
      tests/test_report_content_contract.py before this template edit ships.` Two tests failed, the
      class guard and the construction proof's own precondition. The file was restored and `cmp`-verified
      byte-identical; `VPROBE-03` reproduces the same result through the managed CLI
- [x] No literal count or list over the derived set — `MANDATED_SUMMARY_CELL_FLOOR = 27` is used only
      with `assertGreaterEqual`
- [x] Both existing guards still pass unchanged
- [x] At least one additional measurable cell checked — `Total cards` against the report's own
      `## Card results` row count, with its own pre-rule regression proof
- [x] Revert probe specified with a measured reddened set — `PROBE-E1`
- [x] The named test modules and `tools/skill_payload_budget.py` are green

**Notes:** The measurable/narrative split (17/10 of 27) is the implementer's judgment, recorded with
its criterion in the module comment. That is a reasonable place to leave it; the fail-closed
derivation is what the card required, and it is real.

---

### IMPL-06 — Close the residue guard's own edge case ✅

**DoD checklist:**
- [x] A cell carrying the template's three field names, three zeroes and no command **narrates** —
      re-derived by calling `_measures_category` directly:
      `` `0` worktrees, `0` `impl-save/*` tags, `0` `worktree-wf_*` branches. `` returns
      `False, False, False`, while the implementation report's own measured cell returns
      `True, True, True`
- [x] Both post-rule reports still pass and the pre-rule floors are unmoved (11/11)
- [x] The module comment no longer asserts the closed-over-`0`-alone behaviour as fact — it now names
      the looser `_RESIDUE_COMMAND_SPAN` as the defect IMPL-06 closed
- [x] The constructed fixture no longer passes only by stripping backticks — it is now
      `template_field_names_alone` and keeps the real `` `impl-save/*` `` / `` `worktree-wf_*` ``
      backticks
- [x] Revert probe specified with a measured reddened set — `PROBE-F1`
- [x] `tests.test_report_content_contract` green

---

### IMPL-07 — Run the gate block once, with the round's artifacts already staged ✅

**DoD checklist:**
- [x] `grep -c 're-run the full test suite' start-impl/SKILL.md impl-verify/SKILL.md` reads `0` for
      both — measured
- [x] Both state the single-run-staged rule and the unstage-and-re-run failure path;
      `grep -cE '\bunstage\b'` reads `1` for both — measured
- [x] The two paragraphs are **byte-identical** — extracted from both files and compared with `cmp`:
      404 B, identical
- [x] The wording cannot be read as licence for a verifier to measure less than the whole tree — the
      whole-tree claim survives in `impl-verify/SKILL.md` and is required verbatim in
      `start-impl/SKILL.md` by the IMPL-04 agreement test
- [x] `start-impl/SKILL.md` 29,856 B and `impl-verify/SKILL.md` 29,949 B (down 27 B); the template
      line `tests/test_skill_behaviour.py` pins was not touched
- [x] Revert probe — none was specified for this card, and the card's DoD is the only one here whose
      non-inertness rests on the reconciled contract tests instead; measured below

**Integrator reconciliation, checked rather than accepted.** Both pinning tests previously asserted
two sentences: the ordering rule, and a class-level generalization ("Any gate whose input includes the
round's own artifacts is measured with those artifacts staged, never only before they exist on disk").
The round replaced the whole paragraph, so the generalization is gone from both skills. **The pins
were updated, not weakened**: each test still asserts two exact long sentences, and the second now
pins the unstage-and-re-run failure path that did not exist before. Neither was relaxed to a shorter
or fuzzier substring. What did move is where the class-level rule lives — see `IV-01`.

---

## Holistic audit

### Consistency across cards — ⚠️

The seven cards do not conflict, and the shared files each landed with a single owner as planned:
`references/finding_guard.py` sequenced IMPL-01 → IMPL-02, `start-impl/SKILL.md` sequenced IMPL-04 →
IMPL-07, `tests/test_report_content_contract.py` sequenced IMPL-06 → IMPL-05. The byte cascade was
applied once by the integrator and is correct: a live re-measure with `invocation_bytes()` reproduces
every recorded family maximum exactly — review 66,565, delivery 95,973, experience 118,078, design
50,993 (unmoved), memory 65,274 — and no ceiling moved. Delivery holds **27 B**.

The one inconsistency is between the round's skills and the repository's own instruction file, and it
is recorded as `IV-01` rather than as a card row, because no card's declared scope includes that file.

### Regressions — ✅ with one operating-condition caveat

No card regressed another, and no previously committed verification marked any of these cards
`verified` — this is the guide's first verification — so no `IV-nn` downgrade row is owed under the
optimistic-closure rule.

**Concurrent session on the same working tree.** During this verification another process, working on
the sibling guide `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`,
created and then removed an untracked `iv-probe-spec.json` in the repository root and staged
`docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2028.md`
into the shared index. The tracked working tree still matches HEAD exactly (`git diff --stat HEAD`
empty) and HEAD never moved, so no per-card measurement above was taken against a mutated file. It
does mean the single staged gate-block run below measured **two** rounds' reports, not one. That is
recorded, not hidden: a shared index is not this round's defect, but a reader must know which tree the
numbers describe.

### Missed aspects — ✅

All eight refs the guide plans are the complete open set from the five source reports —
`python3 references/finding_guard.py open --root .` shows exactly those eight against this guide's
implementation report, and no finding from any of the five is unplanned. No sub-floor finding from
those reports was silently dropped.

### Implementation cleanliness — ✅

No debug or WIP code, no commented-out blocks, and no untracked TODO left in any changed file. Every
commit message names its card and its source ref. Documentation moved with the code: the new
on-demand reference is written and cited, and the two skills' report-staging paragraphs were rewritten
rather than patched.

### Quality metrics — see the single staged run

Coverage is reported from the one staged run recorded under `### Single staged gate-block run` below;
no second, unstaged pass was taken, per the contract this round itself installed. Mutation testing is
not configured in this repository; non-inertness is carried by twelve implementation revert probes
plus this verifier's three independent managed probes and one hand-measured deletion probe.

### Security & performance of new code — ✅

The parser change is bounded: `_scan_refs` adds one `finditer` pass over already-matched spans, and
`_blank_spans` is linear in the text with no rescanning. No new input crosses a trust boundary, no
new subprocess is spawned, and no unbounded loop or retry was added. `references/committed-artifact-repair.md`
is prose read on demand and reaches no runtime.

### Single staged gate-block run

**The block was run once with this report staged, and that run was red.** The single failure named
this report as its own subject:

```text
FAIL: test_a_probe_table_written_since_head_carries_the_documented_columns
  (report='docs/impl-guides/…-verify-report-20260818-2037.md')
AssertionError: … reports a count where the template requires the set difference —
name the tests that reddened, or `—` for a declared green control
```

`VPROBE-02`'s reddened cell carried `— (ran=248/248; baseline measured)` plus a prose explanation, and
`rows_recording_a_count` correctly refused it: after `RAN_COUNT` is stripped the residue named no
member and was not an empty-set marker. **This is precisely the defect the staged-run rule exists to
catch, caught on the round that installed the rule** — an unstaged run could not have seen it, because
`tracked_markdown_records()` reads `git ls-files`.

The documented failure path is to unstage and re-run in order to separate a report defect from a tree
defect. That separation was already established by the failing run itself: the test is parameterized
by the report path, asserts only on that file's content, and the same run left the other 1018 tests
and every other gate green. So the report cell was corrected — the reddened column is now `—`, and the
`ran=` counts and the green-control rationale moved into prose beneath the table — and the block was
re-run once with the corrected report staged. No tree file changed between the two runs.

**Confirming staged run — every gate rc 0:**

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | `Ran 1019 tests in 759.614s`, `OK` |
| `coverage report --include='references/finding_guard.py' --fail-under=91` | 93%, rc 0 |
| `coverage report --include='tools/*' --fail-under=83` | 87%, rc 0 |
| `coverage report --include='references/scratch_workspace.py' --fail-under=83` | 84%, rc 0 |
| `coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` | 85%, rc 0 |
| `python3 references/finding_guard.py check --root . --base HEAD` | `ok (604 findings, 353 cards, 215 open); compared 592 of 592 artifacts against the base`, rc 0 |
| `python3 tools/skill_payload_budget.py` | rc 0 |
| `python3 -m ruff format --check .` | rc 0 |
| `python3 -m ruff check .` | rc 0 |
| `python3 -m mypy` | rc 0 |
| `shellcheck --severity=error` over `git ls-files -z -- '*.sh'` | rc 0 |
| `npm ci` | rc 0 |
| `node quality/check-npm-audit.js …` with preserved stdout/stderr/exit-status evidence | rc 0 |
| `timeout 900 npm run test` | rc 0 — 310 tests, 306 pass, 0 fail, 4 skipped, 94.6 s |
| `timeout 900 npm run test:coverage` | rc 0 — receipt `"status":"passed","tests":310` |
| `npm run format:check` | rc 0 |
| `npm run lint` | rc 0 |

Node **22.22.3** was first on `PATH` for both blocks, verified with `node --version` inside each. The
Python baseline the implementation report records (1019) is reproduced exactly, and the Node baseline
(310 / 306 / 0 / 4) is reproduced exactly; no test count dropped.

The guard's open count falls 221 → 215 across this report: the six cards verified here close their
source refs, and `IMPL-03` stays open. The 604th finding is this report's own `IV-01`.

**What changed in this file after the confirming run, and what was re-checked.** A report that records
its own test counts cannot be byte-final before the run that produces them. Filled in afterwards:
three `## Dashboard` numeric cells, this subsection's result tables, and the `## Handoff` Evidence
line. No content-gated cell moved — the `## Probe results` table, the `Reasoning tier applied` field,
the `## Expected effects` `Read how` cell, `## Card verification` and `## Handoff` Scope were all
final at the confirming run. The four gates whose subject *is* report content were then re-run
against these exact bytes rather than assumed: `tests.test_report_content_contract`,
`tests.test_runtime_execution_contract`, `tests.test_lightweight_contract` and
`references/finding_guard.py check`. This is a targeted re-check of an edited artifact, not a third
whole-block measurement — the block itself ran twice, which is the once-plus-one-on-failure the rule
allows.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Doc contract drift | ⚠️ med. | holistic | CLAUDE.md | `IMPL-07` removed the "re-run the full test suite with it staged" instruction from both skills, but `CLAUDE.md`'s report-staging bullet still carries it **and still attributes it to `start-impl/SKILL.md` and `impl-verify/SKILL.md`**, which no longer say it. `CLAUDE.md` is injected into every session in this repository, so an agent following it still runs the documented block twice — the exact ~74-minute duplicate the card exists to remove — and the class-level rule ("any gate whose input includes the round's own artifacts…") now survives only inside that stale bullet. Nothing pins the bullet, so no test caught it. | Rewrite the bullet to the shipped rule: one run with the round's artifacts staged, and unstage-and-re-run only on a red staged run. Keep the class-level generalization, which is still correct and is now homeless. Consider deriving the bullet's agreement with both skills the way `test_the_executor_and_verifier_agree_the_verifier_measures_the_whole_tree` derives its claim, so the next rewrite cannot desynchronize silently. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2037.md#IV-01` | whether `CLAUDE.md`'s report-staging bullet still mandates a re-run that neither skill mandates | From the repository root run `python3 -c "import pathlib; n=lambda p: ' '.join(pathlib.Path(p).read_text(encoding='utf-8').split()); print('claude_mandates_rerun=', 're-run the full test suite with it staged' in n('CLAUDE.md'), 'skills_mandate_rerun=', ('re-run the full test suite' in n('start-impl/SKILL.md'), 're-run the full test suite' in n('impl-verify/SKILL.md')))"` and record both printed values. | `claude_mandates_rerun= True skills_mandate_rerun= (False, False)` |

## Recommendation

- ⚠️ **Selective repair required** — exact repair set `{IMPL-03}` remains on
  `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`.
  Run `/start-impl docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md IMPL-03 docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2037.md`.
- ⚠️ **New target IV planning required** — this report emitted `IV-01`. In-package, run
  `/impl-guide docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2037.md medium`,
  preserving the package floor `medium` and start profile `default`.

The repair set and the IV are independent: `IMPL-03` is a DoD gap on this guide and never routes
through `/impl-guide`; `IV-01` is new lineage and never routes through selective repair.

## Suggested CLAUDE.md Updates

### Known Issues Updates

- ADD, and it is `IV-01`'s own subject: the report-staging bullet under `## Conventions` describes a
  rule this round retired. Until it is rewritten, `CLAUDE.md` and the two skills disagree about how
  many times a role runs the documented gate block.

### Pattern Clarifications

- `## Conventions`, report-staging bullet: state the single-run-staged rule and its unstage-and-re-run
  failure path, and keep the class-level generalization about any gate whose input includes the
  round's own artifacts — that sentence left both skills this round and is currently carried nowhere
  else.

### New Patterns to Document

- **A prose reference is only as checkable as the test that reads it.** `references/committed-artifact-repair.md`
  is cited and therefore guarded against being orphaned, but a citation guard proves nothing about the
  file's existence or its content. A reference asserting exact tool output needs a test that reads
  *that* file and compares it against the tool, not a generic citation sweep. Measured here as a
  248-test `green-control`.

## Next step

Repair `IMPL-03` on the same guide with the selective `/start-impl` command above, and plan `IV-01`
through `/impl-guide` in-package at floor `medium`. Neither substitutes for the other.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`, `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-impl-report-20260818-2001.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`, IV-01
- State: `partial`
- Evidence: `1b66985fc7f04340a83ba4dec0cbafbec383976f`; Python `Ran 1019 tests`, `OK`; Node `310 tests / 306 pass / 0 fail / 4 skipped` under `timeout 900`; four coverage floors rc 0 (93% / 87% / 84% / 85%); `python3 references/finding_guard.py check --root . --base HEAD` → `ok (604 findings, 353 cards, 215 open); compared 592 of 592 artifacts against the base`; three managed verifier probes (2 `match`, 1 declared `green-control`) plus one hand-measured deletion probe with an empty reddened set
- Next: `/start-impl docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md IMPL-03 docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2037.md`
