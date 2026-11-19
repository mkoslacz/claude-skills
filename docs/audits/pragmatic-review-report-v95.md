# Pragmatic Review — v95

## Review moment
- **Date:** 2026-11-19 13:53:29
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 4c10300331020b6e1a5486c5ecee6d7064f5a026 — release: 16.12.20 — an IV replan's verification may name its guide's Source; close-round stages a writer's own deletions
- **Scope:** one consumer stop, taken under the standing G-162 route. The consumer is the Spa.cz mobile API session, cycle `review-cycle-direct-change-20261118-1715` in `/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp`, branch `spa-mobile-api-mr2-review2` at `69ced6db75`, running toolkit 16.12.20. It is the MR2 closing outcome that v94's `recovery.md` set up.
  - **The stop:** the protected outcome reviewer (run nonce `mr2r2-outcome-1795090243`) found all six OPs achieved and emitted no EFF. Its draft `outcome-review-operator-findings-20261118-1713-mr2-second-review-fixes-20261119-1349.md` (27,622 B, SHA-256 `21a7fc7b…3319`) is refused by the staged-role gate. Role `outcome-decision-merge`; `StagedSourceProxyReadingTests.test_staged_source_reports_have_no_undeclared_proxy_readings` fails with 3 defects, OP-01, OP-04 and OP-05.
  - **Code read:** `tests/test_falsifiable_card_contract.py`: `expected_effect_rows`, `proxy_reading_reasons`, `proxy_declaration_defect`, `proxy_reading_defects`, `positive_control_reading_defects`, `expected_effect_full_rows`, `ProxyReadingDeclaresItselfTests` and `StagedSourceProxyReadingTests`. `tools/lifecycle_gate_dispatch.py`: `_with_staged_source_proxy_reader`, `--commit-index` and `gated_commit`. `references/finding_guard.py`: `_ROLE_GATES` and `inline_repair_bound`. `references/review-lifecycle.md`, the proxy bullet. The `outcome-review/SKILL.md` Step 3 and Measurements template. The `operator-brief/SKILL.md` promotion step. `references/inline-repair.md`. The `wave_driver.py launch-outcome` arguments.
  - **Consumer, read only:** read-only `git log` and `git show` of the branch. The `spacz_web_corp-mr2-review2-20261118` evidence run: `outcome/launch-2/prompt.txt`, `args.json`, `binding.json`, `09-payload.out`, the owner draft, `ogate-2.out`, `ogate-2.err`, the rejected copy, and `planning/`.
  - **Where readings ran:** on `git clone --shared` clones under the run directory. `toolkit` is HEAD, for the installed readings. `fix` holds the patch. `consumer` is a sparse (`docs/`) clone at `69ced6db75`, where the draft was staged byte-identical, gated, then unstaged and removed. Nothing was written to the toolkit checkout, the consumer repository or its evidence.
  - **Not repeated** from v49 to v94. v94's CR-01 and CR-02 are released in 16.12.20 and are what made this stop reachable.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.20

## Summary

The proxy rule obliges the author of an emitted expected effect to declare a proxy reading. Its reader also reads
every table whose header carries `Finding` and `Read how`. One such table is a closing outcome's `## Measurements`
table, where `outcome-review` Step 3 has the reviewer run the source row's `Read how` exactly and record it verbatim.
So the gate charges the outcome report with its source's undeclared proxies. The outcome reviewer is never told the
rule exists: zero lines of its 33,494 B launch prompt name a proxy or a negative control. A relaunch would reproduce the
same three rows.

The source report escaped because it never met the reader. It postdates the rule (committed 2026-11-18, rule wired
2026-09-08) and it still fails the reader with the same 3 defects. It was committed by a plain `git commit` with no
`Gate-Receipt` trailer, after only the lossless check that `operator-brief` promotion names. In the toolkit's own
corpus, 145 outcome reports carry 93 proxy-shaped measurement rows, and every outcome committed after the wiring passes:
its source passed the same reader first.

CR-01 stops the reader from treating a re-reading as an emission. It drops any table with a `Value now` column, three
added lines. On the consumer clone, the unchanged protected draft passes the whole staged gate with the fix (exit 0)
and fails without it (exit 1). On 16.12.20 as installed, no sanctioned route recovers the stop.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 4 | ❌ crit. | `tests/test_falsifiable_card_contract.py` `expected_effect_rows`, the header test `if "Read how" in cells and "Finding" in cells:`. Readers fed by it are `proxy_reading_defects` and `positive_control_reading_defects`, run from the staged `StagedSourceProxyReadingTests` over every staged `.md` under `docs/audits/` or `docs/plumbrule/audits/`. Test home: `ProxyReadingDeclaresItselfTests` in the same module | **A finished closing outcome that cannot be committed, and no installed way out.** The consumer cycle has every card verified, O(3) empty and `resume` `verify clean`, so its closing outcome is the last owed step. The gate refuses the protected draft for three rows it copied verbatim from the source (`test.log` §5a: exit 1, `First list contains 3 additional elements`). Under 16.12.20 a relaunch costs another protected owner run, and that run measures the same rows again: outcome-review Step 3 orders a verbatim re-run, and the payload carries 0 lines naming the rule (§6). A hand edit of the draft breaks its bound SHA-256. `--commit-index` commits with no gate and is for writer, integrator and final-wave bytes. A decision row cannot waive a failing reader. The same trap waits for every closing outcome whose source escaped the staged gate | Nothing the rule asks for. The rule binds a row "at emission" and "reaches no row committed before it landed" (`references/review-lifecycle.md`, the proxy bullet). A `Value now` row is a re-reading of another report's committed emission. The outcome's own emissions, its `## Expected effects` rows, are still read: the regression test asserts that the same undeclared grep there is still named. `expected_effect_full_rows` (unreached keys) is a separate scanner and is untouched. Every template that carries `Value now` is a re-reading or has no `Finding` column: outcome-review's Measurements, impl-verify's `## Effect readings` (also a re-reading of source rows, in a guide-root report the staged sweep never selects), and the ingest-learnings and session-learnings entry tables. No test table carries it. Kept green with the fix, one TestCase at a time (§4): `ProxyReadingDeclaresItselfTests` (14), `StagedSourceProxyReadingTests` (7), `NegativeControlKeyCoverageTests` (7), `PositiveControlReadingTests` (5) and `ExecutableReadHowTests` (6). Ruff format and check are clean. Mypy's published scope excludes `tests`, and the file-level count is unchanged at 318 (§8, §9) | `c3667171` (2026-09-04, the rule and reader) and `c70250a0` (2026-09-08, the staged wiring) record the failure the rule was built against: four proxy readings in one round, three invalidated by sibling cards, each costing a later repair round. That failure is the emitting author's, and the class docstring says the staged reader runs "prospectively". No record says an outcome's re-reading must declare the source's proxy. Searched `git log -S proxy_reading_defects`, `git log -S expected_effect_rows`, the `docs/audits` reports that cite the reader (the round-16 and round-23 packages, `operator-decisions-20260910-0025.md`, v33) and CLAUDE.md. CLAUDE.md states the rule "sweeps no committed report, so an older row's undeclared proxy stays undeclared". The 18 toolkit outcome reports with defects all predate the wiring | **Stop reading a re-reading as an emission.** `expected_effect_rows` skips any table whose header carries `Value now`, the column only outcome-review's Measurements table has. `fix.patch`: `tests/test_falsifiable_card_contract.py` +29/−0. Three lines are the reader change (`if "Value now" in cells:`, a reset, `continue`). The other 26 are `test_an_outcome_measurement_of_a_source_reading_is_not_an_emission`, which runs one `assertEqual` over a Measurements table plus an expected-effects table carrying the same undeclared grep: only the emission is named. No new reader, flag, refusal, source lookup or prose |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v95.md#CR-01` | unittest's result line for the regression test, which feeds `proxy_reading_defects` a Measurements table and an expected-effects table that carry the same undeclared grep | `python3 -m unittest tests.test_falsifiable_card_contract.ProxyReadingDeclaresItselfTests.test_an_outcome_measurement_of_a_source_reading_is_not_an_emission` from the repository root. The observable is unittest's own result line, an exact structural reading | At `4c103003`: `FAILED (errors=1)`, because the test is absent. With only the test lines: `FAILED (failures=1)`, reading two refs, the Measurements row's `docs/audits/source.md#OP-01` and the emission's `docs/audits/review.md#CR-01`, against the expected emission alone. With all of `fix.patch`: `OK` (`test.log` §1 to §3) |

## Questions answered

1. **Cause.**
   - **What the reader reads.** `expected_effect_rows` arms on any table header holding both `Finding` and
     `Read how`. It never checks the section. `StagedSourceProxyReadingTests.staged_source_reports` takes every staged
     `.md` under an audit root, whatever its role. The `outcome-decision-merge` role already carries the falsifiability
     reader in `_ROLE_GATES`; `_with_staged_source_proxy_reader` adds it only for `source`. So an outcome report's
     Measurements table (`Finding`, `Class`, `Observable`, `Value at emission`, `Value now`, `Read how`) is read as if
     it were the outcome's own emission. The command is the first backticked span (`read_how_command`), a `grep`, and
     `grep` is in `PROXY_COMMAND_HEADS`.
   - **Why the source passed: it never met the reader.**
     - It was not committed before the rule: `ef3ede25f0`, 2026-11-18, against the wiring of 2026-09-08.
     - Its role and path are inside the reader: `docs/plumbrule/audits/operator-findings-…`, role `source`.
     - Its cells are not declared. Run directly, the reader names the same OP-01, OP-04 and OP-05.
     - Its commit carries no `Gate-Receipt` trailer, the planning evidence holds no gate output, and the consumer
       repository has no hook. `operator-brief/SKILL.md` promotion says "run the lossless check … and commit the
       report", which is what happened.
   - **Does "prospective" exempt the re-read? Yes, and the reader should say so.** The rule's subject is a row at
     emission. An outcome's Measurements row is a measurement of the source's committed row, run verbatim by order of
     Step 3. Charging it with the source's declaration applies the rule to a committed row, which the rule excludes.
   - **How the toolkit's own closing outcomes pass.** The toolkit's sources went through the staged gate, so their
     proxy rows already carry declarations, and the outcome copies the cell. For example,
     `outcome-review-operator-findings-20261118-1704-…-20261118-2041.md` OP-02 runs `l.startswith(...)`, a substring
     method, and passes on its source's declared negative control, re-run at the closing head. Over 145 toolkit outcome
     reports, the 18 that carry defects were all committed before `c70250a0` (the latest at 2026-09-08 04:18, the
     wiring at 17:46). The consumer is the first outcome to meet an undeclared source after the wiring.
   - **What the reviewer is told: nothing.** `outcome-review/SKILL.md` names a negative control once, for the
     concurrent-pair line. The launch prompt holds 0 matches for `proxy` or `negative control` (§6).
     `launch-outcome` has no decisions input.
2. **Recovery on 16.12.20.**
   - **(a) resume the reviewer:** impossible, since the workflow agent has finished.
   - **(b) relaunch with a new nonce:** expected to reproduce the stop. The new reviewer receives the same procedure
     and the same payload. Neither names the rule, and Step 3 tells it to copy the source cell verbatim.
     - **Can a declaration be added without breaking "verbatim"?** Yes, if the reviewer were told. In a scratch copy,
       appending `— proxy: …; negative control: … → …` after the three cells takes the defects from 3 to 0. The
       extracted commands stay identical (`first backticked commands identical: True`, §6).
     - **But nothing on 16.12.20 tells it.** The prompt is generated and digest-bound (`payload_sha256 edeb1cf4…`), and
       `launch-outcome` takes no decisions input. A declaration would also require the outcome owner to author and run
       negative controls for readings it did not emit.
   - **Other routes, measured or read:**
     - A same-attempt successor (`## Superseded report`) exists for implementation reports only.
     - An operator decision row closes findings and cannot make a failing reader pass.
     - `--commit-index` is the ungated verbatim route for writer, integrator and final-wave bytes. Using it would put an
       outcome report past its own staged gate.
     - A plain `git commit`, which is how the source got in, skips the gate. That is not a sanctioned route.
   - **With CR-01:** the unchanged protected draft passes the whole staged gate. Fixture: the sparse consumer clone at
     `69ced6db75` with the draft staged byte-identical. HEAD's dispatcher exits 1 (§5a). The fix clone's dispatcher
     exits 0, with the finding guard `ok (7 findings, 7 cards, 0 open)` and every reader `OK` (§5b). No relaunch is
     needed, the draft's SHA-256 stays as returned, and no round is spent. The exact sequence is in `recovery.md`.
3. **The smallest toolkit change.** CR-01: three reader lines and one test, in one file. It is priced in the row.
   - **Alternatives, priced and dropped:**
     - **Exempt a Measurements row only when its `Read how` is byte-identical to the committed source cell.** That
       resolves each `Finding` ref to its source file in the target root and parses that file's effects table, about
       12 to 15 lines plus a second fixture file. It also refuses the toolkit's own annotated rows, such as "(extracted
       verbatim…; declared negative control…)", unless their declaration matches. It guards only against an outcome
       reviewer substituting its own command, which Step 3 already forbids.
     - **Name the rule in the outcome brief** (`outcome-review/SKILL.md` or the `launch-outcome` payload). That is an
       addition to a mandatory-path file whose bytes move recorded context figures. It would not recover this draft,
       and the protected owner would then author controls for someone else's readings.
     - **Restrict `StagedSourceProxyReadingTests` to the `source` role.** That would also stop reading an outcome's own
       EFF `## Expected effects` rows, which are real emissions.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The proxy-declaration rule and its staged source reader | One staged unittest module per source or outcome report, 114 tests in about 0.6 s | Recorded failure: four proxy readings in one round, three invalidated by sibling cards, each costing a full repair round | `c3667171`, `c70250a0`; `references/review-lifecycle.md` |
| The reader still reading an outcome's own `## Expected effects` rows | An EFF that reuses an undeclared source grep must declare it | That row is a new emission, by the outcome owner, after the rule; the regression test pins it | `fix.patch` regression test |
| `--commit-index` committing with no gate | none here | Its subjects are writer, integrator and final-wave bytes that are gated elsewhere; it is not an outcome-report route | `tools/lifecycle_gate_dispatch.py` `--commit-index` help |
| The outcome draft's bound SHA-256 | The consumer cannot hand-fix three cells | It is what makes the outcome independent; CR-01 removes the need to touch it | `launch-2/09-payload.out`, `binding.json` |

## Additive recommendations found and dropped

- `operator-brief/SKILL.md` promotion naming the staged-role dispatcher beside the lossless check, so a consumer source
  meets the proxy reader before commit. This is how the source escaped, but it is an addition to a skill's text. With
  CR-01, the cost of an escape stays with the source's own falsifiability and is no longer charged to its outcome.
- The outcome brief or `outcome-review/SKILL.md` naming the proxy rule (question 3).
- A source-cell byte-identity exemption in the reader (question 3).

## Inline fit

- **CR-01 fits the bound of `references/inline-repair.md`, as the guard reads it:**
  - It is one commit changing one file, `tests/test_falsifiable_card_contract.py`, +29/−0. The reader it repairs lives
    in that test module, so the whole change is the "one test file whose change only adds lines". `inline_repair_bound`
    over the patch's numstat returns `None` (`test.log` §7).
  - The logic change itself is 3 added lines, inside the 3-line bound even if it is counted as the fix file.
  - The file is neither a lifecycle artifact nor a dependency manifest.
  - Its `Read how` is a backticked command, and the targeted gate runs the staged test module itself.
  - Its subject is a finding admitted into the running version under G-64.
  - **Placement:** not inside a toolkit wave's prepare-to-close window, or while a protected owner is running.
- **The consumer needs a release.** The staged gate runs the readers from `<resolved-toolkit>`, so the fix reaches the
  consumer through 16.12.21 installed in `/Users/botmateusz/workspaces/claude/claude-skills`.

## Open operator questions

None. Admission is the standing G-162/G-64 route. Once CR-01 is released, the consumer's sequence is in `recovery.md`.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `4c10300331020b6e1a5486c5ecee6d7064f5a026`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v95.md`
