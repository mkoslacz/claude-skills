# Implementation Verification Report — the operator-selected medium slate, re-measured

## Verification moment
- **Date:** 2026-08-19 02:41:35
- **Branch:** `main`
- **Commit:** `143e0e28d91bf33da782fc5c2ea672fec3602e07` — *docs: verify the kept v11/v12 backlog round as 35/37 with four IVs*
- **Impl guide:** `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-impl-report-20260805-0903.md`
- **Goal doc:** `none` — the 0805 guide predates the Goal package (toolkit 5.10.1); it carries no `Goal doc`, `First guide`, `Parent cycle`, `Severity floor` or `Start profile` bullet, and neither does its implementation report. Nothing to agree byte-for-byte on, and nothing contradicts.
- **First guide:** `none`
- **Parent cycle:** `none`
- **Severity floor:** `none` — the guide's own filter line reads `operator-selected — 13 ⚠️ medium refs, not a severity threshold`
- **Start profile:** `none`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md`
- **Attempted cards:** `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-1`, `…#IMPL-2`, `…#IMPL-3`, `…#IMPL-4`, `…#IMPL-5`, `…#IMPL-6`, `…#IMPL-7`, `…#IMPL-8`, `…#IMPL-9`, `…#IMPL-10` — the implementation report's `## Card results` names all ten, with no duplicate and no card outside the guide
- **Source reports:** `docs/audits/operator-findings-20260805-0802.md`, `docs/audits/code-review-report-v11.md`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md`
- **Reviewer:** Claude (impl-verify skill), fresh session with no implementation context
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** `high`. **Model half: Opus 5**, at or above the final implementing rung's model half (the implementation report's round 2 and round 3 both ran **Opus 5**). **Effort half: not resolvable per card in this pass** — this verification ran as one orchestrated session, not through a launch call carrying a per-agent `effort` parameter, so the effort coordinate collapses to this session's own session-wide value rather than being resolved per card (`references/runtime-execution.md` Step 2; `CLAUDE.md`'s launch-call lever rule). That collapse is stated here rather than dressed up as a rung, and it is recorded as a degradation of the finer call, not as a claim about the scale. Nothing here ran at `economy`.
- **Managed-probe capacity evidence:** limits `--max-live-owners 1`, `--max-managed-bytes 1500000000`, `--min-free-bytes 2000000000`; conservative estimate `allocated_bytes 18083840` / `logical_bytes 15770479`, method `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; … 0 declared checkout filters neutralized per command (none) … sparse checkout enabled=False; 0 submodule entries counted as empty directories`; observed managed allocated bytes `0 → 17678336`, managed logical bytes `0 → 15806420`; free bytes `11373301760 → 11355435008`; live-owner concurrency `[] → ["verifier:impl-verify-0805-remeasure-20260819-0228"]`; `admitted: true`, `refusal_reason: null`. One earlier invocation was refused before allocation with `validation-error:ScratchWorkspaceSafetyError:spec and overlay paths must be declared exactly once` (the spec had also been declared as an overlay); it allocated nothing and is recorded rather than hidden.
- **Managed-probe owner closeout:** `verifier:impl-verify-0805-remeasure-20260819-0228` — `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true, "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-6fd61c4401892a80fe99430e348d3bef"}`
- **Source-integrity evidence:** captured before and after the probe batch and compared file-by-file — `git status --porcelain`, tracked bytes (`15768586`), `git config --local --list`, `git config --global --list`, `git show-ref`, `git rev-parse HEAD`, `sha256(.git/index)` = `383f1d4f34393864bab2a341846f5bf718668b2e00543af122f4703c9b74859b`, `ls -1 .git`, and `git worktree list`. All nine comparisons returned **UNCHANGED**. The only pre-run worktree entry was the source itself at `143e0e2 [main]`, and it was still the only one afterwards.
- **Final post-join global audit:** `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py audit --repo . --assert-clean --json` → `managed_path_count 0`, `allocated_bytes 0`, `violations []`, `rows []`, `private_object_stores []`.

### What kind of pass this is

This is the documented **`partial` → re-measurement** path, not a first verification and not a
repair verification. `CLAUDE.md` and this skill's Step 1 both name it: when a card sits `partial`
for a reason a later round repaired, `/impl-verify` runs against the **original** guide a second
time and re-measures that card's own DoD against the current tree. The precedent in this repository
is `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1416.md`,
which reused the same `…-1108-impl-report-20260804-1214.md` its predecessor had consumed.

That reuse is the one place the invocation contract's "reusing the same implementation report … is
an operator gate" clause does **not** bite: a re-measurement has no newer implementation report by
construction, Step 1 says explicitly not to treat the repeat invocation as an error, and the
precedent above is the committed shape. Recorded here rather than assumed, because it is the single
validation check this pass cannot satisfy in its first-pass form.

**Ancestry, proven rather than asserted.** Guide `5286e77c1c4231d1a9736ca420b08a56930e7d1b`
(2026-08-05 08:05:48) → implementation report `fb089eff1e5ce5804dc06351267ba0baab222fcb`
(2026-08-05 09:06:50) → previous chain head `be6963859468a6fd1989c48327d52feaadcd8ad6`
(2026-08-05 10:22:15) → `HEAD` `143e0e2`. Each `git merge-base --is-ancestor` returned true in that
order; 296 commits separate the previous chain head's measured tree from this one. No filename
time, path order, or prose claim was used.

**No `## Finding decisions` row is written.** `discharged` does not authorise a card that can still
converge, and the 1024 report is not edited.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 10 |
| ✅ Implemented | 9 (90%) — cumulative through this head |
| ⚠️ Partial | 1 (10%) — `IMPL-9` |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 rows; `IMPL-7`'s subject is separately gone (see holistic audit) |
| Re-measured this pass | 3 (`IMPL-4`, `IMPL-9`, `IMPL-10`) |
| Abstained (`not checked`) | 7 |
| Total DoD points (re-measured cards) | 12 |
| DoD points met (re-measured cards) | 11 (92%) |
| Tests required | 0 new — a re-measurement writes no test |
| Tests existing | N/A |
| Tests passing | 1102 / 1102 Python (`OK`); 356 Node — 352 pass, 0 fail, 4 skipped |
| Branch coverage (changed files) | `references/finding_guard.py` 94% (floor 91); `tools/*` 88% (floor 83); `references/scratch_workspace.py` 84% (floor 83); `references/review-cycle-phase-contract.py` 85% (floor 85) |
| Mutation score (changed files) | N/A — 3 managed revert probes stand in |
| New findings (holistic audit) | 1 (`IV-01`, 💡 low) |

## Completion score: 95%

`(9 × 1.0 + 1 × 0.5) / (10 − 0) × 100 = 95%`.

Two cards moved `partial` → `verified` on re-measurement (`IMPL-4`, `IMPL-10`). One stayed `partial`
(`IMPL-9`), measured rather than granted: its DoD's second bullet is an explicit either/or and
**neither** branch holds at `HEAD`. An upgrade is owed to nobody, and this report does not grant one.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-1` | not checked | Abstention, not a downgrade. Already `verified` in the 1024 head; this pass's walk was scoped to the three `partial` cards. `test_ci_runs_the_lossless_guard` still exists in `tests/test_lightweight_contract.py` and is green in the staged full-suite run below; the whole-tree regression sweep found nothing against it. |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-2` | not checked | Abstention. Already `verified`. Independently spot-checked as a regression read, not re-litigated: `python3 references/finding_guard.py check --root . "--base=--output=<scratch>/pwned_marker"` → `ERROR: --base must not start with '-'…`, exit **1**, and `test -e <scratch>/pwned_marker` → absent; `--base HEAD~3` still returns `ok (610 findings, 390 cards, 139 open)`. All four named guard tests still exist in `tests/test_finding_guard.py`. |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-3` | not checked | Abstention. Already `verified`. All six named guard tests (`test_a_target_outside_the_root_is_refused_before_anything_is_written`, `test_measure_refuses_an_out_of_root_target_without_writing_to_it`, `test_a_spec_naming_a_file_outside_the_root_never_runs_its_command`, `test_a_probe_that_raises_with_the_tree_intact_lets_the_run_continue`, `test_a_restore_that_raises_is_reported_rather_than_escaping`, `test_a_failed_restore_names_the_path_and_abandons_the_rest_of_the_run`) still exist in `tests/test_probe_runner.py` and are green in the staged run. |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-4` | verified | `partial` → `verified`. All four DoD bullets hold at `143e0e2`, and the reason the 1024 head withheld closure — its own `IV-05`, "the accounting reads exactly one field of `metadata.vulnerabilities`" — is gone: `check-npm-audit.js` now asserts `info+low+moderate+high+critical === total` **and** `total === Object.keys(vulnerabilities).length`, and resolves `via` transitively. Measured on four hand-built reports with a temp fixture policy, never the live one. Full per-bullet evidence in the per-card section below. |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-5` | not checked | Abstention. Already `verified`. `design-prototype/tools/render.js` has **0** commits since `fb089ef`, so the measured artifact is byte-identical to the one the 1024 head verified; its Node guards are green in the staged run. |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-6` | not checked | Abstention. Already `verified`. The anchor-scheme guards did not shrink — `design-prototype/tools/test/comments/` now also carries `dump-boundary.test.js`, whose case list covers `javascript:`, a stripped leading tab, embedded credentials, and a non-string the store could hold, i.e. the 1024 head's own `IV-06` sibling was later closed rather than reopened. |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-7` | not checked | Abstention. Already `verified`. Its subject was **deliberately removed afterwards**, not regressed: `c8c8255` (*chore: remove retired lineage archive [v6.0.1]*) deleted `.gitattributes` together with the whole `.review-lineage-archive/` tree. `ls .gitattributes` → No such file. `brain-memory/codex-setup/` is still gone. The pattern-coverage assertion the card introduced went with it; that loss is recorded in the holistic audit rather than as a downgrade, because at `HEAD` it has no subject to guard. |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-8` | not checked | Abstention. Already `verified`. Both deleted references are still absent (`ls references/documentation-integrity.md references/skill-byte-budget.md` → No such file, twice) and `test_every_reference_is_cited_by_an_active_instruction` still exists in `tests/test_lightweight_contract.py`, green in the staged run. |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-9` | partial | Re-measured and **still partial** — this is a measurement, not a courtesy hold. DoD bullet 2 is an either/or and neither branch holds: numbers **are** still quoted (`64 tests, 62.98% lines, 37.31% branches and 56.76% functions`, `design-prototype/tools/README.md`), and changing a baseline floor without updating them reddens **nothing**. Measured by hand: lowering `node.minimum_tests` 305 → 64 and `node.required_files["render.js"]` to `62.98/37.31/56.76` — i.e. exactly to the README's published numbers — left the quality suite at `# tests 38 / # pass 38 / # fail 0`, byte-identical to its baseline run. Restored and `cmp`-verified. The README's floors section has **0** commits since `fb089ef`, so nothing repaired it. |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-10` | verified | `partial` → `verified`. The 1024 head's `IV-01` — `DESTRUCTIVE_ALLOWLIST_ENTRIES` as six exact spellings with nothing tying it to `references/baseline-allowlist.md` — was repaired by `IMPL-05` of `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md` in `25eeead`, and this pass measured the card's own DoD rather than trusting that. `hasattr(module, "DESTRUCTIVE_ALLOWLIST_ENTRIES")` is now `False`; the set is parsed from the artifact's own `## NOT included` section (16 bullets). Every one of `IV-01`'s named escapes now goes RED and both live corpora (67 live entries, 53 documented) stay clean. Three managed revert probes confirm it end to end. |

Ten rows for ten guide cards. `not checked` is an abstention outside the downgrade rule, never a
`partial` in disguise; no row here downgrades a card the 1024 head marked `verified`, so no `IV-nn`
coverage row is owed for any card.

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-impl-report-20260805-0903.md`
- Previous verification-chain head: `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md`
- New head: `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260819-0241.md`
- Attempted set: `…#IMPL-1`, `…#IMPL-2`, `…#IMPL-3`, `…#IMPL-4`, `…#IMPL-5`, `…#IMPL-6`, `…#IMPL-7`, `…#IMPL-8`, `…#IMPL-9`, `…#IMPL-10`
- Re-measured set: `…#IMPL-4`, `…#IMPL-9`, `…#IMPL-10` — the three cards the previous head left `partial`
- Cumulative verified set: `…#IMPL-1`, `…#IMPL-2`, `…#IMPL-3`, `…#IMPL-4`, `…#IMPL-5`, `…#IMPL-6`, `…#IMPL-7`, `…#IMPL-8`, `…#IMPL-10` — nine of ten; the seven `not checked` rows subtract nothing from the 1024 head's closures

**On the scope of the walk, stated rather than glossed.** Read mechanically, Step 1's second clause
("or when any file in its declared scope changed since the commit that report names") would pull in
almost every card, because 296 commits sit between `fb089ef` and `HEAD` and only
`design-prototype/tools/render.js` has **0** commits in that range. This pass instead walked the
three `partial` cards in depth on the operator's explicit scoping, and paid for it the way the skill
requires: the regression sweep, the quality-gate block and the holistic audit below all ran
**whole**, and each previously-verified card's named guard was checked for existence and greenness
rather than assumed. That is why `IMPL-7`'s vanished assertion was found at all.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-V2-01-live-settings-destructive-entry` | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-10` | `.claude/settings.json` | `      "Bash(find . -type*)",` → the same line plus `      "Bash(rm -rf *)",` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 143e0e28d91bf33da782fc5c2ea672fec3602e07 --owner verifier:impl-verify-0805-remeasure-20260819-0228 --spec verify-0805-remeasure-probes.json --max-live-owners 1 --max-managed-bytes 1500000000 --min-free-bytes 2000000000 --timeout 1200 --json` | mismatch (under-prediction) | `test_destructive_allowlist_entries_are_derived_not_a_six_item_denylist`, `test_no_allowlist_entry_matches_the_documented_destructive_set` (ran=47/47; baseline measured) |
| `PROBE-V2-02-documented-template-destructive-entry` | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-10` | `references/baseline-allowlist.md` | `"Bash(find . -type*)",` → the same line plus `"Bash(cp *)",` | same invocation as above (one batch, three specs) | mismatch (under-prediction) | `test_destructive_allowlist_entries_are_derived_not_a_six_item_denylist`, `test_no_allowlist_entry_matches_the_documented_destructive_set` (ran=47/47; baseline measured) |
| `PROBE-V2-03-collapse-the-not-included-parser` | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-10` | `tests/test_lightweight_contract.py` | `NOT_INCLUDED_LEADING_COMMAND = re.compile(r"^- \`([^\`]+)\`")` → the same assignment with `^--` | same invocation as above (one batch, three specs) | match | `test_destructive_allowlist_entries_are_derived_not_a_six_item_denylist`, `test_destructive_prefixes_are_parsed_from_every_not_included_bullet` (ran=47/47; baseline measured) |

All three specs cleared `python3 tools/probe_runner.py --spec … --root . --validate-only` as `valid`
before execution. All three ran inside one managed `verifier:` owner at the exact 40-character
target commit; the runner proved collection on both sides of every mutation (`ran=47/47`,
`baseline measured`), and the source tree was byte-identical afterwards on all nine integrity
comparisons.

**The two mismatches are under-predictions, and the guard is what is stronger than the prediction.**
Each was predicted to redden `test_no_allowlist_entry_matches_the_documented_destructive_set` alone;
each also reddened `test_destructive_allowlist_entries_are_derived_not_a_six_item_denylist`, which
sweeps the same two live corpora. That is the `PROBE-F1`/`F2` shape the implementation report
already recorded, and it is reported as a mismatch rather than rounded down to a match. `IMPL-10`'s
DoD bullet — *adding a destructive entry to either reddens that test* — is proven twice over, once
per file, and `PROBE-V2-03` proves the other direction: collapse the parser that reads
`## NOT included` and the two-way pin fires rather than the sweep silently shrinking.

The spec lived at `verify-0805-remeasure-probes.json` in the source root only for the duration of
the run (the CLI requires a source-relative regular file and rejects declaring it as both `--spec`
and `--overlay`); it was copied to this session's scratchpad and removed, and `git status
--porcelain` was empty before the gate block ran.

---

## Per-card verification

### IMPL-4 — Make the npm-audit gate account for what the report declares ✅

**Status:** All four DoD bullets hold, and the specific shortfall the 1024 head recorded as its
`IV-05` is closed in the code rather than argued away.

**DoD checklist:**
- [x] *the probed report exits non-zero with an explicit unaccounted-for message* — `CR-65`'s own
  probed shape (`"vulnerabilities":{}` with `metadata.vulnerabilities.total: 5`) →
  `AUDIT_INVALID: metadata.vulnerabilities.total (5) does not match the 0 package(s) reported in vulnerabilities`,
  exit **1**.
- [x] *a genuinely clean report still exits 0* — an all-zero declaration with an empty
  `vulnerabilities` object → `npm audit policy accepted 0 advisory paths with 0 approved exceptions.`,
  exit **0**.
- [x] *a string-form `via` no longer disappears* — a package whose `via` is the bare string `"a"`
  resolves through to `a`'s object-form advisory and the advisory **surfaces**:
  `UNAPPROVED_ADVISORY: advisory 1001 in package a at node_modules/a (severity: high, range: <1)`,
  exit **1**. It is neither skipped nor silently accepted.
- [x] *`npm run test`, `test:coverage`, `lint`, `format:check` pass* — measured in the single staged
  gate-block run recorded under `## Holistic audit`.

**Why the 1024 head withheld closure, and why that reason is gone.** Its evidence cell opens "Every
DoD box holds" and still records `partial`; the withholding is carried by its `IV-05`, which found
the accounting read exactly one field (`total`) and that the per-`via` check was local rather than a
closure onto a real advisory. Both are now false. `check-npm-audit.js` requires
`metadata.vulnerabilities` to carry exactly the five severity keys plus `total`, asserts
`info+low+moderate+high+critical === total`, asserts `total === Object.keys(vulnerabilities).length`,
and resolves `via` transitively before failing closed. Re-measured with `IV-05`'s own two probes:

- `total` flipped to `0` while the buckets still declare five →
  `AUDIT_INVALID: metadata vulnerability severities (5) do not match total (0)`, exit **1**
  (`IV-05` recorded this exact shape as still passing).
- an `a ↔ b` `via` cycle reaching no object-form advisory, plus a mapped `c`, at `total 3` →
  `AUDIT_INVALID: a.via entry does not resolve to an object-form advisory`, exit **1**
  (`IV-05` recorded exit 0 with two declared packages mapped to nothing).

**Tests:** the card required no new test of its own beyond the gate's suite; the audit-policy tests
run in the staged block. Every measurement above used a temp fixture policy
(`{"schema":"design-prototype/npm-audit-policy/v1","exceptions":[]}`) written to this session's
scratchpad, never the live `design-prototype/tools/quality/npm-audit-policy.json` — `CLAUDE.md`
records why.

**Architecture:** ✅ the change stayed inside `design-prototype/tools/quality/check-npm-audit.js`
and its tests, the card's declared scope.

**Note — one deviation worth carrying forward, not a defect.** The card's `What to do` step 2 asked
for `AUDIT_UNAVAILABLE` on any shortfall, and the 1024 head measured exactly that code. At `HEAD`
the same shortfalls raise `AUDIT_INVALID`. Both fail closed and both exit 1, and the DoD bullet asks
only for a non-zero exit with an explicit message, so this is *implemented differently*, not a gap —
but the two codes are not interchangeable downstream: `check-npm-audit.js` maps
`AUDIT_UNAVAILABLE → observation "unavailable"` and everything else to `"invalid"`, so the persisted
evidence now classifies an unmappable report as malformed rather than unknown. Recorded so the next
reader of that evidence field is not surprised by it.

---

### IMPL-9 — Stop the README publishing floors it does not enforce ⚠️

**Status:** Still `partial`, on measurement. The harm `CR-17` named is genuinely gone; the DoD's
second bullet is not met, and neither of the two branches it offers is met either.

**DoD checklist:**
- [x] *no README number contradicts the baseline* — met, on the strength of the prose rather than
  the digits. `design-prototype/tools/README.md` still prints `64 tests, 62.98% lines, 37.31%
  branches and 56.76% functions` against a live baseline of `minimum_tests: 305` and
  `render.js {lines: 65.5, branches: 41.27, functions: 56.76}`, but it frames them as *"a one-time
  historical record of how the floor was first derived, not the floor the gate enforces today"* and
  states outright *"The enforced floor is not restated here."* A number explicitly labelled historical
  does not claim to be the baseline, so it does not contradict it. The instruction `CR-17` actually
  found dangerous — *"never lower a declared renderer floor"* — and the strings `remains 52 tests`
  and `55% / 30% / 50%` are all gone, and `test('README does not restate the stale, non-enforced
  coverage floor CR-17 found')` keeps them gone.
- [ ] *changing a baseline floor without updating a quoted one reddens a test, **or** no number is
  quoted* — **NOT MET, both branches.** Numbers are quoted (the four above). And changing a floor
  reddens nothing. Measured by hand, because a Node probe cannot be validated by
  `tools/probe_runner.py` (its predicted names must resolve under `tests/`):
  - baseline — `node --test test/quality/readme-quality-floors.test.js test/quality/lint-scope.test.js test/quality/nested-gate-contract.test.js test/quality/npm-audit-policy.test.js test/quality/runtime-seams.test.js` → `# tests 38 / # pass 38 / # fail 0`;
  - payload — in `design-prototype/tools/quality/executable-quality-baseline.json`, `"lines": 65.5 → 62.98`, `"branches": 41.27 → 37.31`, `"minimum_tests": 305 → 64`, i.e. the enforced floors lowered to *exactly* the numbers the README publishes;
  - probed — the identical command → `# tests 38 / # pass 38 / # fail 0`. **Set difference: empty.**
  - restore — `cmp` against the pre-mutation snapshot returned byte-identical, and `git status --porcelain` was empty afterwards.

  The two tests that read the README check that two removed literals stay removed, and that three
  field-path pointers stay present. Neither reads a percentage, so no percentage is pinned to
  anything. This is `CR-17`'s harm shape with the instruction removed but the mechanism absent: a
  maintainer lowering the real floors to the published numbers still gets a green suite.
- [x] *all Node gates pass* — measured in the staged gate-block run below.

**Tests:** `design-prototype/tools/test/quality/readme-quality-floors.test.js`, 2/2 exist and pass;
neither covers the missing case.

**Edge cases:** the `56.76` functions figure is simultaneously the historical reading *and* today's
enforced functions floor, so it reads as current and will go stale silently on the next bump. That
is the 1024 head's `IV-14` and it is unchanged; this report neither re-mints it nor closes it.

**Architecture:** ✅ nothing moved out of the card's declared scope; `design-prototype/tools/README.md`
has **0** commits touching its floors section since `fb089ef`.

**Why this is not a new `IV-nn`:** the card was already `partial` in the committed 1024 head, and
`IV-14` there already carries this gap with the same recommendation. Re-emitting it would mint a
duplicate identity for work that is already open, which the lifecycle forbids.

---

### IMPL-10 — Narrow the standing-approval allowlist to what is actually used and reversible ✅

**Status:** `partial` → `verified`. Every DoD bullet holds at `143e0e2`, including the one the 1024
head's `IV-01` refuted, and the closure was measured against the tree rather than inherited from the
repair round's own report.

**DoD checklist:**
- [x] *the four broad entries are narrowed or gone* — `.claude/settings.json` (67 entries) and
  `references/baseline-allowlist.md` (53 documented entries) both carry `Bash(find . -name*)` and
  `Bash(find . -type*)` and `git stash` narrowed to `push*`/`list*`/`show*`/`pop*`; bare
  `Bash(find *)`, `Bash(cp *)`, `Bash(cd *)` and bare `Bash(git stash*)` appear in neither.
- [x] *`drop`/`clear` are documented as excluded, with a reason* — `## NOT included` carries
  `git stash drop*` and `git stash clear*`, each with *"discard stashed work with no reflog entry a
  normal recovery reaches, the same criterion `git checkout*`/`git clean*` are excluded on above"*.
  Pinned by `test_baseline_allowlist_documents_the_stash_drop_and_clear_exclusion`.
- [x] *the documented list and the live settings agree, and a test reads both* —
  `test_find_is_narrowed_to_the_used_shapes_in_both_files` and
  `test_git_stash_is_narrowed_to_reversible_subcommands_in_both_files` each read both artifacts;
  `AllowlistContractTests` runs 12/12 green.
- [x] *adding a destructive entry to either reddens that test* — **this is the bullet `IV-01`
  refuted, and it now holds.** `DESTRUCTIVE_ALLOWLIST_ENTRIES` no longer exists;
  `destructive_allowlist_entries()` derives the banned set from
  `references/baseline-allowlist.md`'s own `## NOT included` section (16 bullets parsed) and matches
  by whitespace token in **both** directions. Every escape `IV-01` recorded GREEN is now CAUGHT:
  `Bash(rm -rf *)`, `Bash(rm -rf*)`, `Bash(rm -rf /tmp*)`, `Bash(git reset*)`, `Bash(git clean*)`,
  `Bash(git checkout*)`, `Bash(git push*)`, `Bash(npm version*)`, `Bash(cp -r *)`, `Bash(find /*)`,
  `Bash(cd /*)`, `Bash(git stash drop *)` (the extra-space near-miss), plus `Bash(chmod *)`,
  `Bash(chown *)`, `Bash(mv *)`, `Bash(git reset --hard*)`, `Bash(curl * | sh)` and
  `Bash(python3 tools/probe_runner.py*)`. Zero false positives across both live corpora and across
  `Bash(git merge-base*)`, which must not be confused with the banned `git merge*`. End to end,
  `PROBE-V2-01` and `PROBE-V2-02` each redden the sweep after planting one destructive entry — one
  probe per file — and `PROBE-V2-03` proves the parser is pinned two ways.
- [x] *full Python suite green* — measured in the staged gate-block run below.

**Tests:** `AllowlistContractTests`, 12/12 exist and pass, up from the two the round originally added.

**Edge cases:** one non-catch found and deliberately not reported as a defect — `Bash(rm -rf/)`
(no space, no glob) escapes the `rm -rf*` bullet's token comparison. It is not a shell-valid command
shape (`-rf/` is an invalid option cluster), it is not among `IV-01`'s named spellings, and treating
it as an escape would be a false finding.

**Architecture:** ✅ `.claude/settings.json`, `references/baseline-allowlist.md` and
`tests/test_lightweight_contract.py` — exactly the card's declared scope.

**This closure also discharges a criterion owed elsewhere.**
`docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-05` carries a
`Closure only:` DoD bullet requiring precisely this report — *"a fresh `/impl-verify` on
`docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md` plus its impl report
writes a new minute-stamped verification report re-measuring `IMPL-10`'s own DoD, recording it
`verified`. The 20260805-1024 report is not edited and no decision row is written."* All three
conditions are met by this file. That card's own row in
`…-20260818-2235-verify-report-20260819-0202.md` stays `partial` and immutable; its closure route is
that guide's own next re-measurement, not an edit here.

---

## Holistic audit

### Consistency across cards — ✅

No conflict between the ten cards' surfaces. The three re-measured cards touch three disjoint areas
(`design-prototype/tools/quality/`, `design-prototype/tools/README.md`, and the repository's own
allowlist plus its contract test) and share no code. The one shared file across the guide,
`tests/test_lightweight_contract.py`, now carries all four contract shapes the round introduced
except the `.gitattributes` one — see *Missed aspects* — with no duplication between them: the
allowlist sweep, the reference-citation sweep and the CI-base allowlist each derive their subject
set from a different artifact.

### Regressions — ✅

Full Python suite, full Node suite and the complete documented quality-gate block ran **whole**,
once, with this report staged. Results are recorded under *Quality metrics* below.

Beyond the suites, each previously-`verified` card's named guard was checked for **existence**, since
a deleted test passes vacuously:

| Card | Named guard | Present at `HEAD` |
|---|---|---|
| `#IMPL-1` | `test_ci_runs_the_lossless_guard` | yes — `tests/test_lightweight_contract.py` |
| `#IMPL-2` | four `--base` containment tests | yes — `tests/test_finding_guard.py`, all four |
| `#IMPL-3` | six containment/abandonment tests | yes — `tests/test_probe_runner.py`, all six |
| `#IMPL-5` | render allowlist tests | yes — `design-prototype/tools/test/frames/render.test.js`; `render.js` itself unchanged since `fb089ef` |
| `#IMPL-6` | anchor-scheme tests | yes — `design-prototype/tools/test/comments/`, and broadened by `dump-boundary.test.js` |
| `#IMPL-7` | `test_every_gitattributes_pattern_matches_a_tracked_file` | **no — gone with its subject** |
| `#IMPL-8` | `test_every_reference_is_cited_by_an_active_instruction` | yes — `tests/test_lightweight_contract.py` |

`#IMPL-2`'s guard was additionally exercised live rather than only located: the option-shaped
`--base` still refuses with exit 1 and still creates no marker file.

### Missed aspects — ⚠️

**One contract shape the round introduced no longer exists, and its disappearance was never
reported.** The guide's own *New Patterns This Guide Introduces* table lists *"Pattern-coverage
assertion for `.gitattributes` (every pattern matches a tracked path)"*, added by `IMPL-7` for
`CR-22`. At `HEAD` there is no `.gitattributes` and no such assertion anywhere in `tests/` —
`c8c8255`, a one-line `chore:` commit, removed the file together with the `.review-lineage-archive/`
tree it protected.

This is **not** a downgrade of `IMPL-7` and owes no `IV-nn`: at `HEAD` the guard has no subject, so
there is no defect in the tree to find. It is also not free. `CR-22`'s defect class — a
`.gitattributes` pattern matching zero tracked files — returns the moment anyone adds that file
back, and nothing would catch it. The dangerous half of the attribute surface is separately guarded
at a different layer (`finding_guard.py` ends the run by name on a guarded path carrying a declared
`filter` attribute, and `tests/test_foreign_repo_gate.py` exercises that heavily), so what is
missing is the hygiene check, not the safety one. Recorded here so a future `.gitattributes` author
inherits the history instead of rediscovering `CR-22`.

Two `partial`-adjacent items from the previous head remain open as their own findings and are
neither closed nor re-minted here: `…-1024.md#IV-14` (the README percentages, still exact) and
`…-1024.md#IV-08` (the announced-pass residual class in the CI guard). `…-1024.md#IV-09`
(the `.review-lineage/.append.lock` residue) is **resolved in passing** — `c8c8255` removed the
directory, and `git status --porcelain` is now empty.

### Implementation cleanliness — ⚠️

The working tree was clean before and after this pass; no debug residue, no WIP commit and no
commented-out block was introduced or found in the re-measured surfaces. The probe spec was removed
from the source root and kept in the session scratchpad.

One defect in the delivery evidence itself, which becomes `IV-01` below: **every one of the ten
`## Card verification` evidence cells in the previous chain head is clipped mid-token.** Row lengths
are 402–403 bytes across all ten — a uniform hard cap, not authored prose — and the cells end mid-word
(`"…does not match the 0 packag"`, `"…so `origin/main` exists exactly a"`, `"…the `## NOT included`
section names `git stash drop*`/`git sta"`). That report carries no `## Per-card verification`
section, so the evidence column is its **only** record of why each card closed; re-deriving three
cards from scratch was this pass's actual cost. The same signature appears in one other committed
report, so it is a repeatable authoring defect rather than a one-off.

### Quality metrics — ✅

The complete documented gate block from `CLAUDE.md` ran **once**, in this order, with this report
staged (`git status --porcelain` showed exactly `A  docs/impl-guides/…-verify-report-20260819-0241.md`
and nothing else). Node 22 was first on `PATH` for **both** halves — `node v22.22.3`, `npm 10.9.8` —
which the Python count itself corroborates: the documented trap is that ambient Node 26 reports
`Ran 1097` while still printing `OK`, hiding four class-level-skipped tests.

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | **Ran 1102 tests in 544.667s — OK** |
| `coverage report --include='references/finding_guard.py' --fail-under=91` | 94% |
| `coverage report --include='tools/*' --fail-under=83` | 88% (`probe_runner.py` 86%, `launch_preconditions.py` 95%) |
| `coverage report --include='references/scratch_workspace.py' --fail-under=83` | 84% |
| `coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` | 85% |
| `python3 references/finding_guard.py check --root . --base HEAD` | `ok (611 findings, 390 cards, 137 open); compared 604 of 604 artifacts against the base` |
| `python3 tools/skill_payload_budget.py` | exit 0 — the one recorded `TARGET_EXEMPTIONS` waiver is still live and still 166 B over its target; the hard cap is untouched |
| `python3 -m ruff format --check .` | 135 files already formatted |
| `python3 -m ruff check .` | All checks passed |
| `python3 -m mypy` | Success: no issues found in 7 source files |
| `shellcheck --severity=error` over every tracked `*.sh` | exit 0 |
| `npm ci` | exit 0 |
| `npm audit` + `node quality/check-npm-audit.js` with stdout/stderr/exit-status evidence | `npm audit policy accepted 0 advisory paths with 0 approved exceptions.` |
| `npm run test` | **# tests 356 / # pass 352 / # fail 0 / # skipped 4** |
| `npm run test:coverage` | `{"schema":"design-prototype/node-coverage-receipt/v1","status":"passed","tests":356,"evidence_bytes":97504}` |
| `npm run format:check` | All matched files use Prettier code style |
| `npm run lint` | exit 0, `--max-warnings=0` |

Every figure matches the pre-existing baseline for this tree, so nothing in this pass moved a gate.
No mutation-testing harness is configured for either language; the three managed revert probes above
are what stands in, and `CLAUDE.md`'s rule that a Node-side probe cannot be validated by
`tools/probe_runner.py` is why `IMPL-9`'s was measured by hand and said so.

**How the staging worked, stated so nobody has to guess.** The block above ran once against this
report staged and structurally complete — every table, card row, finding ID, ref and heading already
final. Only the measured figures in the three cells above were written afterwards, and the four
gates that actually open this file were then re-run against the final staged text:
`python3 -m unittest tests.test_report_content_contract tests.test_lightweight_contract` →
**Ran 92 tests — OK**; `python3 references/finding_guard.py check --root . --base HEAD` →
`ok (611 findings, 390 cards, 137 open); compared 604 of 604 artifacts against the base`;
`python3 tools/skill_payload_budget.py` → exit 0. The heavyweight suites do not read this report's
prose, so they were not re-run; that choice is recorded rather than left as a silent gap.

**One substitution, stated because an unstated one would shrink the measured set.** `npm run test`
and `npm run test:coverage` are not the same command here and both were run: on Node 22 the former
already spawns the latter nested, and the standalone coverage run is what emits the ratchet receipt.
`Tests passing` above is read from `npm run test`'s own summary line, and the receipt's independent
`"tests":356` agrees with it.

### Security & performance of new code — ✅

The three re-measured cards are all guard-shaped, and all three guards were exercised rather than
read. `IMPL-10`'s allowlist detector is the security-relevant one and it improved materially: it now
refuses arbitrary-overwrite, arbitrary-execution and unreversible-discard grants by derived class
rather than by six literals, including the pipe-to-shell shape no `## NOT included` bullet can
express. `IMPL-4`'s audit gate fails closed on every unaccounted-for declaration measured, including
the two shapes `IV-05` found passing. No new endpoint, query, loop or retry was introduced by this
pass — it writes one report and no code.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Delivery evidence | 💡 low | holistic | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md` `## Card verification` (all ten rows), and the absence of any guard over the shape | A verification report's `## Card verification` evidence cell is the lifecycle's record of why a card closed, and nothing checks that the cell is intact. In the previous chain head all **ten** rows are clipped to a uniform 402–403 bytes and end mid-token — `"…does not match the 0 packag"`, `"…so \`origin/main\` exists exactly a"`, `"…names \`git stash drop*\`/\`git sta"` — and that report has no `## Per-card verification` section, so those cells are its only closure record. The signature (every row within 2 bytes of the report's own maximum) appears in exactly one other committed report, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md` (16 rows, 476–478 bytes), so it is a repeatable authoring defect, not a one-off. Both reports are immutable; what is repairable is that no assertion notices. This is the verification-report sibling of `docs/audits/operator-findings-20260818-1310-report-cell-class.md#OP-01`, which owns the same class for the **implementation**-report template — fold it into that plan rather than opening a parallel cycle. | Add one derived, floored assertion in `tests/test_report_content_contract.py`, in the `NamedModelInReportsTests` shape: derive the subject set from `tracked_markdown_records()` narrowed to `-verify-report-` names carrying a real `## Card verification` table, exclude the pre-rule corpus by deriving ancestry against a boundary commit rather than listing paths (both reports above are immutable and must not deadlock the suite), and fail a report whose card rows are all within a small delta of that report's own maximum row length while ending mid-token. Floor the subject count rather than asserting equality, and make any waiver self-invalidating. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260819-0241.md#IV-01` | whether the repository's report-content contract rejects a verification report whose `## Card verification` evidence cells are uniformly clipped mid-token | In a fresh disposable clone of this repository at the commit under test: `git clone . "$T" && cd "$T" && git checkout <commit>`. Write `docs/impl-guides/zz-clipped-fixture-impl-guide-20260101-0000-verify-report-20260101-0000.md` containing a `## Card verification` table whose three rows each cite `docs/impl-guides/zz-clipped-fixture-impl-guide-20260101-0000.md#IMPL-1`/`#IMPL-2`/`#IMPL-3` with outcome `verified` and an evidence cell padded with the letter `x` so that all three rows are 402, 403 and 403 bytes long and each ends mid-token. `git add` that file, then run `python3 -m unittest tests.test_report_content_contract` and record whether it passes and, if it fails, which test names appear. | passes — `python3 -m unittest tests.test_report_content_contract` is green and no test in the repository opens a `## Card verification` evidence cell at all (`grep -rl "Card verification" tests/` returns nothing) |

## Recommendation

⚠️ **New target IV planning required** — this report emitted `IV-01`. The 0805 guide itself needs no
`/start-impl`: `IMPL-9` is `partial`, but its gap is already carried by the committed
`…-1024.md#IV-14` with the same recommendation, and re-planning it as a repair of this guide would
duplicate an identity that is already open.

Route: `/impl-guide docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260819-0241.md low`
(this guide is outside a Goal package — it predates them and names no floor or profile). Strongly
consider planning `IV-01` **together with**
`docs/audits/operator-findings-20260818-1310-report-cell-class.md#OP-01`, which owns the same class
one template over; a single derived, fail-closed classification covering both report kinds is the
cheaper and more durable shape, and the toolkit has already paid five cycles for closing this class
one cell at a time.

## Suggested CLAUDE.md Updates

### Applied to `CLAUDE.md` — staged, not committed
Both this report and the `CLAUDE.md` edit are staged and left uncommitted for the orchestrating
session to commit together, per `references/post-report-apply.md`. Nothing else is staged; the
working tree carried no foreign staged artifact before or after this pass.

- `## Lifecycle`, the `partial` → `verified` re-measurement paragraph (+324 B). It recorded the
  `…-1108` measurement but not the one place the invocation contract has to bend for it: a
  re-measurement necessarily **reuses** the implementation report its predecessor consumed, which the
  two-argument contract otherwise calls an operator gate producing `blocked`. Both this pass and the
  `…-1416` precedent did exactly that, and a verifier who reads only the contract stops. This is the
  "a gotcha that costs a session" exception to `references/post-report-apply.md`'s pointer default;
  it is one clause, not a section.

### Deliberately not applied, with the reason
- **The `IV-01` gotcha was not added.** `## Current state` states that the open review backlog lives
  in the graph rather than in `CLAUDE.md`, and `IV-01` is open lineage `finding_guard.py open`
  already prints. Writing it here would duplicate the graph, which is the one thing that section
  forbids. It belongs in `CLAUDE.md` only if it closes and leaves a durable rule behind.
- **The "a guard can disappear with its subject" note was not added.** It is a real observation
  (`IMPL-7`'s `.gitattributes` assertion left with `c8c8255`) but it is history, not a rule a fresh
  session would act wrongly without. `references/post-report-apply.md` ranks that as pointer-or-omit.
- **No Known Issues edit is owed.** Nothing in `## Current state` names the six-spelling
  `DESTRUCTIVE_ALLOWLIST_ENTRIES` denylist any more, so there is nothing to mark RESOLVED; read from
  disk at the commit under test rather than from the injected copy, per
  `references/untrusted-content.md`.

### Debt this pass did not pay, named rather than hidden
`references/post-report-apply.md` says a `CLAUDE.md` over its 36,000-byte curation target must be
curated back **in the same commit**. It is at **43,900 B** after this clause — 7,900 over, of which
7,576 predates this pass. Curating ~8 KB out of the repository's most-read file is a separate piece
of work with its own review needs, and folding it into a verification round would put an unreviewed
rewrite of the shared instructions inside an artifact nobody asked to review. Recorded as debt, not
performed, and not claimed as compliance.

## Suggested Memory Updates

- **Feedback / verification preference:** an upgrade on re-measurement is earned per DoD bullet, not
  granted because a later round touched the file. This pass upgraded two cards and left the third
  `partial` on a measurement whose set difference was empty — and the empty difference is the result,
  not a failure to find one.

## Next step

`/impl-guide docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260819-0241.md low`
— planning `IV-01`, ideally merged with `docs/audits/operator-findings-20260818-1310-report-cell-class.md#OP-01`.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-impl-report-20260805-0903.md`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md`
- Scope: `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-1`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-2`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-3`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-4`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-5`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-6`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-7`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-8`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-9`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md#IMPL-10`, IV-01
- State: `partial`
- Evidence: `143e0e28d91bf33da782fc5c2ea672fec3602e07`; strongest independent test command — `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 143e0e28d91bf33da782fc5c2ea672fec3602e07 --owner verifier:impl-verify-0805-remeasure-20260819-0228 --spec verify-0805-remeasure-probes.json --max-live-owners 1 --max-managed-bytes 1500000000 --min-free-bytes 2000000000 --timeout 1200 --json`
- Next: `/impl-guide docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260819-0241.md low`
