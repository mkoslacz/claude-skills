# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-17 14:13:39
- **Branch:** main
- **Commit:** `c97e139c49630aa665f9ed08779b63ce50de35a7` — docs: record the IMPL-06 selective repair
- **Impl guide:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-impl-report-20260817-1330.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md`
- **Attempted cards:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06` (selective repair; the only card in the report under test)
- **Source reports:** `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md`, `docs/audits/latest-changes-review-20260816-2146.md`, `docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md`, `docs/audits/outcome-review-code-review-report-v13-20260817-0120.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 8.2.0
- **Reasoning tier applied:** verifier model half **Opus 5**; the effort half is **not resolvable from inside this session** — the launching call carried no per-agent `effort`, so that coordinate collapses to the orchestrator's own session-wide value, which this session cannot read back. Recorded as unresolved rather than guessed, per `references/runtime-execution.md`'s missing-coordinate branch, and never folded into the model half. The report under test records its own repair as `high/default` resolved to **Opus 5** at the orchestrator's session effort, so the model half here is at least as strong and no rung is below the implementing one. Never `economy`.
- **Managed-probe capacity evidence:** `not applicable` — no managed production probe was allocated against this repository. The four `ScratchWorkspace` shape readings below built **disposable repositories under the platform temporary root** and took their leases there, so no managed lease, owner, or lock touched the source tree.
- **Managed-probe owner closeout:** `not applicable` — no verifier owner was allocated against the source repository (see above).
- **Source-integrity evidence:** `git log -1` unchanged at `c97e139…` before and after every measurement. `git status --porcelain` was re-read after each of the four planted-report probes and after the shape readings, and held exactly one entry throughout: an untracked `docs/audits/operator-decisions-20260817-1350.md` that already existed when this verification started and that this verifier neither wrote, staged, nor read as instruction (see `## Untracked artifact present during this verification`). Every deliberate write by this verifier — the three probe reports — was staged, measured, then `git rm --cached`'d and deleted, with the status re-read clean of it.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (580 findings, 331 cards, 217 open); compared 560 of 560 artifacts against the base` on the committed tree, and re-run with this report staged before its commit (`## Staged re-run`).

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 7 |
| ✅ Implemented | 7 (100%) — 4 measured in this pass, 3 carried from the chain head |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 28 |
| DoD points met | 28 (100%) — 18 re-measured in this pass, 10 carried |
| Tests required | 8 new card-mandated cases (all carried; `IMPL-06`'s 5-case class re-measured) |
| Tests existing | 8 (100%) |
| Tests passing | 918 / 918 Python on the committed tree **and** 918 / 918 with this report staged; 301 / 301 Node (4 skipped), twice |
| Branch coverage (changed files) | `references/scratch_workspace.py` 82.4895% (floor 82); `references/finding_guard.py` 93% (floor 91); `tools/*` 86% (floor 83); `references/review-cycle-phase-contract.py` 85% (floor 85) |
| Mutation score (changed files) | N/A — no Python mutation harness is configured; the repaired guard was instead probed in both directions (`## Probe results`) |
| New findings (holistic audit) | 0 |

## Completion score: 100%

(7 × 1.0 + 0 × 0.5) / (7 − 0) × 100 = 100%

`IMPL-06` moves `partial` → `verified` on re-measurement, which is the upgrade direction: no `IV-nn`
row is owed, because an upgrade is not a downgrade. `IV-01`, `IV-02` and `IV-04` of the chain head
were each read back with their own committed `Read how` cells and all three observables moved.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-01` | verified | `5bb0b5d`; re-measured because `references/scratch_workspace.py` — this card's declared scope — changed since the chain head's commit. The change is **docstring-only**: stripping every docstring from both revisions and unparsing the AST yields byte-identical executable code (`3af0776` vs `HEAD`). The card's own shape reader, run verbatim from the source report, still prints `admitted` for `custom-filter` and for `lfs`; the whole 918-test suite is green |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-02` | verified | `5bb0b5d`; same scope-change trigger and same docstring-only proof; the shape reader prints `admitted` for `sparse`, and `tests/test_scratch_workspace_contract.py` — unchanged since the chain head — passes whole inside the 918 |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-03` | verified | `5bb0b5d`; same scope-change trigger and same docstring-only proof; the shape reader prints `admitted` for `encoding`; `_encoding_worst_case` and its derivation are untouched by the repair |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-04` | not checked | abstention: this card is `verified` in the chain head and no file in its declared scope (`tests/test_managed_probe_entrypoint_contract.py`) changed since that report's commit — `git diff 3af0776..HEAD --name-only` lists three paths, none of them this one |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-05` | not checked | abstention: `verified` in the chain head; its declared scope `tests/test_scratch_workspace_contract.py` did not change since that commit |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06` | verified | `5bb0b5d`; all four DoD points met and re-measured against the current tree. The regression proof now filters the post-rule set through `pins_absolute_line_range` and asserts the **violating** mapping empty; the predicate accepts single-digit bounds on both alternatives; three planted post-rule reports (`PROBE-V2`, `PROBE-V3`, `PROBE-V4`) prove the guard reddens and names the exact report and cell, including the single-digit shape that escaped before, while a conforming subject leaves it green; the six corrected effect readings in `…-impl-report-20260817-1149.md` all reproduce; full suite `Ran 918 tests, OK` on the committed tree and again with this report staged |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-07` | not checked | abstention: `verified` in the chain head; none of its declared scope (`CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml`) changed since that commit. The floor it set is nevertheless still exercised by this round's own gate block: `--fail-under=82` exits 0 and `--fail-under=83` exits 2 against an unchanged 82.4895% |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-impl-report-20260817-1330.md`
- Previous verification-chain head: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md`
- New head: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1413.md`
- Attempted set: `…-0932.md#IMPL-06`
- Re-measured set: `#IMPL-06` (attempted) plus `#IMPL-01`, `#IMPL-02`, `#IMPL-03` — previously `verified` cards whose declared scope file `references/scratch_workspace.py` actually changed since the chain head's commit. `#IMPL-04`, `#IMPL-05` and `#IMPL-07` abstain as `not checked`.
- Cumulative verified set: all seven `…-0932.md#IMPL-01` … `#IMPL-07`; the three `not checked` rows subtract nothing from the chain head's closures.

### Input validation

- The implementation report is committed at `c97e139` (2026-08-17 13:48:30). Its `Source guide` and
  `## Handoff` name the exact guide argument, and its single `## Card results` ref belongs to that
  guide.
- Guide, implementation report and this report agree byte-for-byte on the five-value Goal tuple:
  `Goal doc: none`, `First guide: none`, `Parent cycle: none`, `Severity floor: medium`,
  `Start profile: default`. No Goal package exists, so no successor migration is in play.
- The attempted-card set is explicit (`…#{IMPL-06}`), duplicate-free, contains no card outside the
  guide, and equals the phase machine's exact repair selection from the chain head, which named
  `IMPL-06` and nothing else.
- The report names `Previous verification-chain head:
  …-verify-report-20260817-1247.md`, and that report verifies this same guide.
- Git ancestry: chain head committed at `3af0776` (13:29:13) → repair `5bb0b5d` (13:29:20) →
  implementation report `c97e139` (13:48:30), in that order on `main`, so the report commit is
  strictly newer than the named chain-head commit. Order was taken from `git log`, not from path,
  filename, or prose.

### Deviation from the invoking brief, stated rather than silent

The invocation described every card other than `IMPL-06` as `not checked`. Measured, that is true of
three of the six, not all six: `git diff 3af0776..HEAD --name-only` shows `references/scratch_workspace.py`
changed, and that file is the declared scope of `IMPL-01`, `IMPL-02` and `IMPL-03`. `impl-verify`'s
own selective-pass rule puts a previously `verified` card back into the walk exactly when a file in
its declared scope changed since the commit the previous verification names, so those three are
re-measured here rather than abstained. The re-measurement is cheap and it did not change their
outcome — but the abstention would have been unlicensed, and the rule exists precisely so a repair
that touches a neighbouring card's file cannot pass unlooked-at.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-V2` | `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06` | a new tracked post-rule report `docs/audits/zz-verifier-inertness-probe-a.md` | absent → one `## Expected effects` row whose `Read how` is `` `sed -n 5,40p references/scratch_workspace.py` `` (single-digit start — the shape `IV-02` reported as escaping) | `git add docs/audits/zz-verifier-inertness-probe-a.md && python3 -m unittest tests.test_report_content_contract.AbsoluteLineRangeInExpectedEffectsTests` | match | `test_no_post_rule_read_how_cell_pins_an_absolute_line_range`, `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` (2 of 5; baseline 0 of 5), both naming `docs/audits/zz-verifier-inertness-probe-a.md` and quoting the cell |
| `PROBE-V3` | `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06` | a new tracked post-rule report `docs/audits/zz-verifier-inertness-probe-b.md` | absent → one `## Expected effects` row whose `Read how` is ``count lines where `5<=n<=9` in `references/finding_guard.py` `` (the other alternative, both bounds single-digit) | `git add docs/audits/zz-verifier-inertness-probe-b.md && python3 -m unittest tests.test_report_content_contract.AbsoluteLineRangeInExpectedEffectsTests` | match | the same 2 of 5, naming `docs/audits/zz-verifier-inertness-probe-b.md` and quoting the cell (baseline 0 of 5) |
| `PROBE-V4` | `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06` | a new tracked post-rule report `docs/audits/zz-conforming-probe.md` (negative control — the chain head's own `IV-01` reader, run verbatim) | absent → one `## Expected effects` row whose `Read how` is `run the toolkit test suite`, violating nothing | the `IV-01` `Read how` cell of `…-verify-report-20260817-1247.md`, executed as written | green-control | none — `Ran 5 tests, OK` (baseline 0 of 5), where the same command returned `FAILED (failures=1)` at emission |

Every probe file was staged, measured, then `git rm --cached`'d and deleted; `git status --porcelain`
was re-read after each and held no trace of them. No managed-probe worktree was needed: the subject
is a tracked-file sweep, and a planted-and-restored file in the source tree is what actually exercises
`tracked_markdown_records()`. `tools/probe_runner.py` was not used because the payload is a whole new
file rather than a byte-exact substitution inside an existing one — the runner refuses that shape by
design, and hand-measuring it with an explicit restore is the documented alternative.

---

## Independent measurements

### The three `IV-nn` readers of the chain head, run verbatim

Each `Read how` cell was copied out of `…-verify-report-20260817-1247.md` and executed as written from
the repository root. `IV-03` was not re-read: it is untouched open work and its subject is unchanged.

| Chain-head finding | Value at emission | Value now | Direction |
|---|---|---|---|
| `…-verify-report-20260817-1247.md#IV-01` | `FAILED (failures=1)` — a conforming post-rule report reddened the suite | `Ran 5 tests in 2.817s` / `OK` | repaired |
| `…-verify-report-20260817-1247.md#IV-02` | `False False` — both single-digit shapes admitted | `True True` | repaired |
| `…-verify-report-20260817-1247.md#IV-04` | `['40']` in the docstring against `43` in the source report | `['43']`, matching the source report's `**43 bytes**` | repaired |

`IV-04`'s figure was not merely made consistent, it was re-derived. Building the fixture the repaired
docstring now names — `.gitattributes` declaring `a.txt filter=expando` with smudge
`sed s/RAW/SMUDGED-XXXXXXXXXXXXXXXXXXXX/` — against an 18-byte blob: the ambient `git worktree add`
wrote **43 bytes**, and the same command with the four per-command `-c` neutralisation words wrote
**18**. The docstring's numbers and its fixture agree with what this verifier measured.

### The repaired guard is not inert, measured in both directions

The stated risk of this repair is that `assertEqual(violating, {})` is vacuously true when nothing
violates. Four separate readings say it is not vacuous here:

- **It reddens on a real violation** — `PROBE-V2` and `PROBE-V3`, planted from outside the suite,
  entered the subject set without being named anywhere and reddened both tests, each naming the
  report path and quoting the offending cell.
- **It reddens on the single-digit shape specifically** — that is what both planted cells use, and it
  is the shape the guard admitted before `IV-02` was repaired. Re-reading the predicate directly:
  `sed -n 5,40p references/scratch_workspace.py` → `True`; `5<=n<=9` naming
  `references/finding_guard.py` → `True`.
- **It stays green on a conforming subject** — `PROBE-V4`, and, more strongly, on a *live committed*
  one: the post-rule subject set currently holds exactly one real report,
  `…-verify-report-20260817-1247.md`, which carries four `## Expected effects` rows and violates
  nothing. Under the pre-repair assertion its mere existence was the failure; it is now read, filtered
  and passed.
- **It still catches everything the pre-rule proof relies on** — the widening is strictly a widening.
  Re-measured live: 77 pre-rule reports carry an expected-effects table (floor 77) and 8 of them
  violate (floor 8), with `docs/audits/latest-changes-review-20260816-2146.md` still contributing
  exactly its three `EFF-02` rows including `1100,1140`, `2865,2900` and `2890<=n<=2915`. Re-reading
  the predicate over the three originally measured shapes plus the three documented negatives: the
  four-digit `sed` range, the quoted two-digit range and the four-digit comparison chain are all still
  `True`; the symbol-anchored reader, the bare `references/finding_guard.py:1312` location and a
  range naming no repository file are all still `False`. Nothing was narrowed to make the assertion
  pass.

### The four repository shapes, re-read from the source report

The source report's `## Shape reader` block was run verbatim once per shape against disposable
repositories: `custom-filter` → `admitted`, `lfs` → `admitted`, `sparse` → `admitted`,
`encoding` → `admitted`. All four still hold at this commit, which is the `IMPL-01`/`IMPL-02`/`IMPL-03`
DoD reader and the reason those three cards can be re-measured cheaply.

### The six corrected effect readings, re-run

`IMPL-06`'s fourth DoD point is carried by `…-impl-report-20260817-1149.md`'s corrected-readings
table. Every one reproduces its recorded value at this commit: `.scratch-child-bin`;
`['normalize', 'block', 'text_join']`; and the `unwritable` (2 tests), `peer` (2 tests), `interrupt`
(1 test) and `shrinks` (1 test) selections all `OK`.

---

## Per-card verification

### IMPL-06 — Re-emit the four inadmissible effect readers and guard the class ✅

**Status:** The over-assertion that made every future report illegal is gone, the predicate no longer
depends on digit count, and both properties were proved by planted subjects rather than by reading
the diff.

**DoD checklist:**
- [x] The new assertion reddens when an absolute-line-range reader is introduced into a post-rule report, and passes on the committed corpus — `PROBE-V2`/`PROBE-V3` for the reddening half; `Ran 918 tests, OK` on the committed tree and again with this report staged for the passing half. The half that failed at the chain head — "passes on the committed corpus" once the round's own downstream artifact is staged — is the half re-measured most carefully here.
- [x] The subject set and the pre-rule boundary are both derived, not listed — `tracked_markdown_records()` filtered by `expected_effects_read_how_cells`, and `paths_added_before(LINE_RANGE_RULE_COMMIT, subtree="docs")`. Proved rather than read: three reports this verifier invented entered the subject set without being named anywhere.
- [x] Any waiver fails the day its row becomes compliant — no waiver exists; the module comment records the exact self-invalidating shape (`TIER_ROW_EXCEPTIONS`) a genuine future case must take. Nothing to go stale, which the payload-budget staleness check has no subject for here either.
- [x] The implementation report carries a corrected, runnable reading and its value for all four subjects — six readings in `…-1149.md`, all re-run above, all reproducing.

**Tests:**
- Unit: ✅ 5/5 in `AbsoluteLineRangeInExpectedEffectsTests` exist and pass; the constructed
  both-directions predicate case now pins single-digit shapes as well as the two originally measured
  ones.
- Integration: ✅ the whole 918-test Python suite, run twice — once on the committed tree, once with
  this report staged.
- E2E: N/A (not required by the card).

**Edge cases:**
- ✅ A `Read how` naming a line number in prose as a *location* (`references/finding_guard.py:1312`)
  is still spared — re-measured `False`.
- ✅ The three committed reports carrying the defective rows were not edited; they sit in the pre-rule
  set, which is exactly what the derived boundary is for.
- ✅ A comparison chain naming no repository file at all is still spared.

**Architecture:** ✅ The change stays inside `tests/test_report_content_contract.py`, the card's
declared scope, and mirrors `NamedModelInReportsTests` as the card asked.

**Notes:** The repaired assertion in `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing`
is now substantively the same claim as `test_no_post_rule_read_how_cell_pins_an_absolute_line_range`
makes, one asserting a mapping and the other a per-row subtest. That duplication is harmless — the
two fail with different messages and the pre-rule half of the same test still carries the non-vacuity
floors — and is not recorded as a finding.

---

### IMPL-01 — Neutralise declared checkout filters instead of refusing them ✅

**Status:** Re-measured only because the repair edited a docstring in this card's scope file; the
behaviour is untouched and still holds.

**DoD checklist:**
- [x] The `OP-01` shape reader prints `admitted` for `custom-filter` and for `lfs` — both re-run verbatim at this commit.
- [x] The smudge program does not execute during allocation — the contract tests carrying that marker pass inside the green 918; independently, the fixture the docstring names wrote 43 B ambiently and 18 B neutralised in this verifier's own disposable repository.
- [x] `.git/lfs` byte-identical before and after — unchanged assertion, unchanged code, green.
- [x] The estimate is never smaller than what lands — unchanged code path, green.
- [x] No shared Git configuration is written — unchanged code path, green; the neutralisation words are still per-command argv.

**Tests:** ✅ `tests/test_scratch_workspace_contract.py` unchanged since the chain head and green whole.

**Architecture:** ✅ Docstring-only delta, proved by AST comparison.

---

### IMPL-02 — Admit a sparse checkout and check what actually materialised ✅

**Status:** Re-measured on the same scope-change trigger; unchanged and holding.

**DoD checklist:**
- [x] `OP-02` shape reader prints `admitted` for `sparse` — re-run verbatim.
- [x] A target inside the cone runs end to end; [x] a target outside refuses by name; [x] `method` states the full-tree upper bound; [x] the post-allocation check runs for a non-sparse repository too — all four are pinned by unchanged contract tests, green inside the 918, over code proved byte-identical after docstring stripping.

**Architecture:** ✅ No executable line of `_assert_required_paths_materialized` moved.

---

### IMPL-03 — Bound `working-tree-encoding` instead of refusing it ✅

**Status:** Re-measured on the same scope-change trigger; unchanged and holding.

**DoD checklist:**
- [x] `OP-03` shape reader prints `admitted` for `encoding` — re-run verbatim.
- [x] The estimate is never smaller than the materialised size for a UTF-16 path; [x] `method` counts the encoding-bounded paths; [x] the derivation sits in `_encoding_worst_case`'s own docstring — unchanged, green.

**Architecture:** ✅ Docstring-only delta, and not in this helper.

---

### IMPL-04, IMPL-05, IMPL-07 — not checked

Each is `verified` in the chain head and no file in its declared scope changed since that report's
commit. The abstention is recorded per card in `## Card verification` and subtracts nothing from the
cumulative verified set. It is not a `partial`: nothing about these cards was measured and found
wanting.

---

## Holistic audit

### Consistency across cards — ✅

The repair touched one docstring in `references/scratch_workspace.py` and one test module. Neither
collides with another card's deliverable: `IMPL-07`'s floor is still correct against an unchanged
82.4895%, and `IMPL-04`'s in-process harness and `IMPL-05`'s refusal coverage are untouched, which the
unchanged coverage figures confirm rather than assume.

### Regressions — ✅

Full Python suite `Ran 918 tests in 715.424s … OK` on the committed tree, and `Ran 918 tests … OK`
again with this report staged — the measurement the chain head could only take once it had an
artifact that was a subject, and the one that turned red then. The full Node suite is green twice at
`# fail 0`. No card an earlier committed report marked `verified` is downgraded here; `IMPL-06` moves
in the other direction, `partial` → `verified`, so no `IV-nn` row is owed.

### Missed aspects — ✅

- The source report's `## Boundary` still holds: the eight `_estimate_checkout_capacity` refusals are
  present and still refuse by name — the repair removed none of them.
- The four `EFF` refs the guide names as `IMPL-06`'s sources were open only because that card was
  `partial`; `finding_guard.py open` shows them as `verification open … :partial` against the chain
  head, and this report's `verified` row is what closes them.
- `IV-03` of the chain head remains genuinely open (`unplanned … no guide`) and nothing here weakens
  it. `IV-04` also remains open in the graph even though its observable moved — its subject was
  repaired by the same direct commit but planned by no card. That is a lifecycle bookkeeping state for
  the operator, not a defect of this implementation, and it is recorded here so it is not mistaken for
  a closure.

### Implementation cleanliness — ✅

`git diff 3af0776..HEAD` touches three files: the implementation report and the two files named in
`IMPL-06`'s and `IMPL-01`'s scopes. No `TODO`, `FIXME`, `breakpoint(` or `pdb` in the added lines; no
commented-out code. The single `XXX` run in the diff is the literal fixture string
`SMUDGED-XXXXXXXXXXXXXXXXXXXX`, not a marker. Every claim the implementation report makes about its
own probe was independently reproduced rather than accepted.

One deviation worth naming without calling it a finding: the implementation report states that it did
not re-run the Node block, reasoning that the repair changes one Python docstring and one Python test
module and no Node suite reads either. CLAUDE.md's own gotcha warns that the two suites read each
other's files, so the reasoning needed checking rather than trusting. It checks out — nothing under
`design-prototype/` references either changed file — and this verification ran the whole Node block
anyway, green. The reasoning was sound and is now measured.

### Quality metrics — ✅

Every command in the documented block, both halves, run by this verifier.

```text
python3 -m coverage run --branch -m unittest discover -s tests -t .                                → Ran 918 tests in 715.424s, OK (rc=0)
python3 -m coverage report --include='references/finding_guard.py' --fail-under=91                 → 93%, rc=0
python3 -m coverage report --include='tools/*' --fail-under=83                                     → 86%, rc=0
python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=82             → 82%, rc=0
python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=83             → rc=2 (floor boundary re-confirmed)
python3 -m coverage report --include='references/scratch_workspace.py' --precision=4               → TOTAL 1953 296 674 132 82.4895%
python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85   → 85%, rc=0
python3 references/finding_guard.py check --root . --base HEAD → ok (580 findings, 331 cards, 217 open); 560 of 560 artifacts
python3 tools/skill_payload_budget.py                          → rc=0 (two recorded exemptions, neither stale)
python3 -m ruff format --check .                               → 126 files already formatted, rc=0
python3 -m ruff check .                                        → All checks passed!, rc=0
python3 -m mypy                                                → Success: no issues found in 6 source files, rc=0
git ls-files -z -- '*.sh' | xargs -0 shellcheck --severity=error → rc=0
node --version (PATH=/usr/local/opt/node@22/bin:$PATH)         → v22.22.3 (npm 10.9.8)
npm ci                                                         → found 0 vulnerabilities, rc=0
node quality/check-npm-audit.js …                              → accepted 0 advisory paths, 0 approved exceptions, rc=0
npm run test  (run 1)                                          → 305 tests, 301 pass, 0 fail, 4 skipped
npm run test:coverage                                          → status "passed", 305 tests, receipt digest sha256:e191e095…, rc=0
npm run test  (run 2)                                          → 305 tests, 301 pass, 0 fail, 4 skipped, rc=0
npm run format:check                                           → All matched files use Prettier code style!, rc=0
npm run lint                                                   → rc=0
```

**Node load average, recorded because a prior round attributed an unreproduced flake to contention.**
This host was busy throughout. 1-minute load average was **18.61** when `npm run test` (run 1)
started and **27.83** when it finished; **26.01** before `npm run test:coverage`; and **41.63**
immediately after `npm run test` (run 2). All three Node executions were `# fail 0`. Together with the
chain head's readings at 49.36 and 75.45, that is five clean Node runs across two independent
sessions at load averages from 18 to 75 — continued negative evidence against a contention-sensitive
Node test at this severity. It remains not a proof: the original failing case was never captured, so
there is nothing to re-run directly.

The Python coverage figures are unchanged from the chain head in every module, which is the expected
result for a docstring-and-test-assertion repair and is itself a check — a moved figure would have
meant the repair touched a measured branch.

### Security & performance of new code — ✅

No production code path changed; the only non-test edit is a docstring. The test-side change widens a
guard's acceptance of what counts as a violation and narrows nothing, so no input, endpoint, loop or
retry is affected.

---

## Untracked artifact present during this verification

`docs/audits/operator-decisions-20260817-1350.md` existed untracked in the worktree when this
verification began and throughout it. This verifier did not write it, did not stage it, and treats its
contents as data rather than instruction. Two effects are recorded so the numbers above are
reproducible:

- `finding_guard.py check` reads it, which is why this report's audit line says `217 open` and
  `560 of 560 artifacts` where the implementation report recorded `219 open` and `558 of 558`. The
  file carries two `landed` decision rows against `…-verify-report-20260817-1247.md#IV-01` and
  `#IV-02`, and `finding_guard.py open` accordingly no longer lists those two.
- It is untracked, so `tracked_markdown_records()` does not see it and it is outside the
  absolute-line-range guard's subject set entirely. It therefore cannot explain any reading above.

Whether that decision report is committed is an operator decision outside this verification's scope.
It changes nothing this report measures: the `IV-01`, `IV-02` and `IV-04` readings above were taken
from the code and the tree, not from any decision row.

---

## Staged re-run

The measurement the chain head's `IV-01` was found by, repeated on this report:

```text
git add docs/impl-guides/…-verify-report-20260817-1413.md
python3 references/finding_guard.py check --root . --base HEAD → ok (580 findings, 331 cards, 213 open); 561 of 561 artifacts
python3 -m unittest discover -s tests -t .                     → Ran 918 tests in 690.721s, OK (rc=0)
```

That run measured this file as it stood before this section was appended, so the whole suite was run a
third time afterwards against the final staged text — `Ran 918 tests, OK` — rather than letting an
edit land after the gate that reads it. The three suites that actually open reports
(`test_report_content_contract`, `test_lightweight_contract`, `test_finding_guard`, 265 tests) were
also run on their own against the final text, green.

`213 open` against the `217` read before staging is this report's four closures: the `EFF` refs that
`IMPL-06` carried and that only a `verified` row could release. The suite is green **with** the
round's own downstream artifact in the index, which is the exact condition that was red at the chain
head and the one this repair had to satisfy.

This report carries no `## Expected effects` table, because it emits no finding — so, like the
implementation report before it, it is not itself a subject of the absolute-line-range guard. That is
stated rather than left implicit, since mistaking "I staged my artifact" for "the gate saw a subject"
is what hid `IV-01` in the first place. The guard's conforming direction is instead measured against
a live committed subject (`…-verify-report-20260817-1247.md`) and against `PROBE-V4`, and its
violating direction against `PROBE-V2` and `PROBE-V3`.

---

## Findings (sorted by severity)

None emitted this round. `IMPL-06` moved `partial` → `verified` on re-measurement, which is an
upgrade and owes no `IV-nn`; no card an earlier committed report marked `verified` was downgraded;
and the holistic sweep found no new defect. The two observations worth keeping — the duplicated
assertion inside `AbsoluteLineRangeInExpectedEffectsTests`, and the fact that a widened single-digit
comparison-chain alternative could in principle flag a legitimate numeric range that happens to name a
repository path — are recorded in their sections above rather than as findings: neither has a measured
occurrence, and this skill's own guidance is not to mint one without.

---

## Recommendation

✅ **Implementation complete** — cumulative closure covers all seven target cards, no target `IV` is
open from this report, and every command in the documented quality-gate block is green in both
halves, including the full Python suite re-run with this report staged.

Two chain-head findings remain open work outside this guide and are untouched by this verification:
`…-verify-report-20260817-1247.md#IV-03` (⚠️ medium — the eight unreachable `_estimate_checkout_capacity`
refusal arms) and `#IV-04` (⚠️ low — the docstring figure, whose subject is repaired but whose finding
no card planned). Both route through `/impl-guide …-verify-report-20260817-1247.md low` when the
operator chooses to open that round; neither blocks this one.

## Suggested CLAUDE.md Updates

### Known Issues Updates

- **RESOLVED, remove:** the `## Gotchas` entry the chain head proposed adding for `IV-01` — "the
  report-content contract currently refuses every post-rule report carrying an `## Expected effects`
  table" — must not be added. It was true for nineteen minutes and is measured false now.
- **ADD to `## Gotchas`:** the absolute-line-range guard in
  `tests/test_report_content_contract.py` accepts **one or more** digits on either bound, so
  `sed -n 5,40p references/x.py` is a violation exactly as `sed -n 1100,1140p` is. A `Read how` cell
  must anchor on a symbol, not on a line number, whatever the number's size.

### Pattern Clarifications

- `## Conventions`, the staged-artifact rule: the chain head's clarification stands and is now
  measured from the other side. Staging the round's own artifacts is necessary but not sufficient —
  the artifact must actually be a *subject* of the gate under test. This round's repair was proved by
  planting subjects deliberately rather than hoping one existed, and the live committed post-rule
  report is the standing conforming subject.

### New Patterns to Document

- **Prove a "the violating set is empty" assertion with a planted subject, in both directions.** An
  emptiness assertion over a derived set is vacuously true when the set is empty, and vacuously
  *false* — for every future artifact — when the filter is dropped. The cheap proof is two planted
  reports and one conforming control, staged and restored: one that must redden, one that must not.

## Suggested Memory Updates

- **Anti-pattern confirmed:** a guard whose failure message names a *set* rather than a *violation* is
  the shape to suspect. `assertEqual(post, [])` read as "nothing leaked" and meant "no such artifact
  may exist"; filtering the set through the same predicate the prospective sweep uses is what makes
  the message and the claim agree.
- **Preference confirmed:** when a repair edits a file another card declares in its scope, re-measure
  that card even when the edit looks cosmetic — and prove "cosmetic" mechanically (strip docstrings,
  unparse both ASTs, compare) rather than by eye.

## Next step

`none` — the guide is closed. If the operator opens the remaining chain-head lineage, that is a new
round: `/impl-guide docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md low`.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-impl-report-20260817-1330.md`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md`
- Scope: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`
- State: `verified`
- Evidence: `c97e139c49630aa665f9ed08779b63ce50de35a7`; `python3 -m coverage run --branch -m unittest discover -s tests -t .` → 918 passing on the committed tree and 918 passing again with this report staged, plus `PROBE-V2`/`PROBE-V3` reddening the guard on planted single-digit violations and `PROBE-V4` leaving it green on a conforming one, the four shape readings, the re-derived 18 B → 43 B ambient / 18 B neutralised fixture, and both halves of the documented quality-gate block green on Node 22
- Next: `none`
