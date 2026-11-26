# Pragmatic Review — v109

## Review moment
- **Date:** 2026-11-26 18:00:35
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 6a91e8fdfdd436831a802372e01b9ac086777f17 — docs: record G-298..G-303 (v107 via P1, unattended guardian start, the 1718 verification-report exception, the validated Codex wrapper)
- **Scope:** one reader false positive, the one G-301 sent to the next pragmatic review.
  - **The refusal.** The protected verifier's draft of `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-verify-report-20261126-1718.md` passed `round_close.py preflight --role verification`. The staged dispatcher then refused it in two sweeps, `CardResultReadingBindingTests.test_every_post_rule_report_stamps_its_own_copied_readings` and `CanonicalProbePayloadEvidenceTests.test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit`. Both gave "#IMPL-4: the Evidence cell quotes a mapping literal but names no commit". The only braces in that cell are the placeholder `{root}`.
  - **The decision.** `docs/audits/operator-decisions-20261126-1741-guardian-unattended.md#G-301` admitted the report once, with `read at \`bde1d571\`` added (`8129598b`).
  - **Toolkit text read:**
    - `tests/test_report_content_contract.py`: `card_result_reading_errors`, `_mapping_literals`, `card_result_cell_termination_errors`, `card_result_cell_truncation_errors` and `CardResultReadingTests`;
    - `tests/test_report_content_contract_2.py`: `_prospective_report_cell_violations` and `report_payload_violations`;
    - `tests/test_report_content_contract_3.py`, its imports and its shard docstring;
    - `tools/round_close.py`: `render_report` and the `preflight` command;
    - `tools/report_preflight.py`: `draft_errors`;
    - `references/review-lifecycle.md`, the card Evidence rule;
    - `references/inline-repair.md` and `references/finding_guard.py` `inline_repair_bound`.
  - **History read:**
    - `c65699f6`, round 17 `IMPL-8`, which introduced the rule against `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-06` (`F-79`);
    - `fef49364`, which added `_mapping_literals` and the guide key-set check;
    - `c4d38eb2` and `0c808539`, the truncation and termination siblings.
    - Searched v49 to v106 for `mapping literal`, `card_result_reading_errors`, `_mapping_literals` and `placeholder`. v70 and v76 measured this reader, for first-span dating and mapping-count equality, and v50 priced `render_report`. None of them measured a placeholder. The v107 draft and the v108 brief concern other subjects.
  - **Where readings ran.** Fresh `git clone --shared` clones under `…/c30-next-20261116/v109/`:
    - `clone`, at the reviewed commit, holds `fix.patch` (unstaged until the final gate);
    - `e2e`, at `bde1d571`, reproduces the verifier's own state with the unedited draft staged at the 1718 path.
    - The scripts are in `scripts/`, and every reading is in `test.log` beside this report.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.27

## Summary

**The defect.** `card_result_reading_errors` decides that a cell holds a reading by raw braces: `evidence.find("{")`, then `rfind("}")`. It never asks whether a reading parses. So any brace placeholder, such as `{root}`, `{path}` or `{n}`, triggers the commit-dating rule. The 16.12.28 verifier's report failed on this. Clearing it took one operator decision and one exception edit of a protected report.

**The brief's suggested predicate is too wide.** The suggestion was to skip a cell when no mapping parses. Over the 657 committed cells the rule reads today, that skip would stop dating 62 of them. Only 24 of those 62 are placeholders. The other 38 are real readings: JSON with `true`/`false`, elided dicts such as `{'type': …}`, and code fragments.

**The fix.** It masks the one shape that is never a reading: a brace span that starts with a letter or `_` and holds only word characters, spaces, `.`, `,` or `-`. That releases exactly the 24 placeholder cells. It changes 3 added lines and 1 removed line in `card_result_reading_errors`'s gate, and it leaves the commit check, the key-set check and both brace siblings untouched. It fits the inline bound.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 5 | ⚠️ med. | `tests/test_report_content_contract.py` `card_result_reading_errors`: the gate `open_brace, close_brace = evidence.find("{"), evidence.rfind("}")`, which admits a brace placeholder as a "mapping literal" | **It refused a verification report that holds no undated reading.** That cost one operator decision (G-301), one exception edit of a protected verifier's report and one more gated commit (`8129598b`). The unedited draft fails the staged dispatcher's report-reader gate with exactly the two sweeps (Run 7a: `FAILED (failures=2)`, 346 tests, 60 s). On synthetic cells, `{root}`, `{path}`, `{n}` and two placeholders each yield 1 refusal while `_mapping_literals` returns `[]`. That holds under both headings and on both routes: the direct reader, and `_2`'s `_prospective_report_cell_violations`, which `report_payload_violations` calls (Run 1). Twenty-four committed cells carry only placeholders, among them `{commit}`, `{guide}`, `{STEP}`, `{error}` and `{external-temporary-storage}` (Run 12). All of them had to name a commit to pass. | **Nothing.** With the fix, the four placeholder cells read 0 refusals. The controls still read 1 each: a real dict, a JSON dict with `true`, an elided dict, a placeholder beside a real dict, and an empty dict `{}`. A dict stamped with its own commit reads 0 (Run 5). `CardResultReadingTests` (13 tests, including the key-set, reordered, omitted and partial-dict cases), `CardResultCellTerminationTests` (4) and `CardResultCellTruncationTests` (8) pass, as do both binding sweeps, the payload integration test and the prose and shard sweeps (Run 6). The payload sweep passes over the committed corpus too (Run 8, 89 s). The released cells are all placeholders. The rule now reads 633 of the 657 cells (Run 12). | **Recorded, and kept.** OP-06/F-79 (`c65699f6`): "a reading copied from a writer worktree ships unchallenged". Its subject was `ownership_guard_line: 759`, a pasted value. `fef49364` read the copied reading structurally for the key set. Neither record names a placeholder, and no test pins one (`grep -n "{root}\|{path}" tests/test_report_content_contract.py` finds none in `CardResultReadingTests`). | **Mask placeholders before the brace gate.** In `tests/test_report_content_contract.py`, add `TEMPLATE_PLACEHOLDER_SPAN = re.compile(r"\{[A-Za-z_][\w .,\-]*\}")` and gate on `masked = TEMPLATE_PLACEHOLDER_SPAN.sub("", evidence)`. `_mapping_literals` and the commit check still read the unmasked cell. That is +3/−1. In `tests/test_report_content_contract_3.py`, add `CardResultPlaceholderTests` (+49/−0): one placeholder test and one negative-control test with three real undated readings. **Inline fit: yes** for the bound: `inline_repair_bound` returns `None` (Run 10). The subject clause needs this finding admitted under G-64 through `/add-to-cycle`, and the commit must not land inside a protected verifier's window. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v109.md#CR-01` | whether a card Evidence cell whose only braces are `{root}`, `{path}` or `{n}` passes the commit-dating reader, while three real undated readings beside them are still refused | From the repository root run `python3 -m unittest tests.test_report_content_contract_3.CardResultPlaceholderTests`. This is an exact structural reading: unittest's own result line over the real `card_result_reading_errors`, with exact list equality on the refusal | `FAILED (errors=1)` at `6a91e8fd`, where the class is absent (Run 11). With the test file alone it is `FAILED (failures=2)`: both placeholder subtests return the "names no commit" refusal (Run 4a). With `fix.patch` it is `OK`, 2 tests (Run 4b). |

## Questions answered

1. **Reproduced, on both routes.**
   - **Synthetic cells.** On `_card_result_fixture`, under both `## Card results` and `## Card verification`, the placeholder cells each give 1 refusal while `_mapping_literals` gives `[]` (Run 1).
   - **The second route.** The second failing sweep reaches the same function through `_2`'s `_prospective_report_cell_violations`, which looks up `card_result_reading_errors` on the first module by name. `report_payload_violations` calls that lookup, so both sweeps print the same error. Run 1 shows the payload route giving the identical count for every case.
   - **The real draft.** The verifier's draft gives the IMPL-4 refusal on both routes (Run 1). Staged at its 1718 path in `e2e` at `bde1d571`, the dispatcher refuses it with exactly the two named sweeps (Run 7a).
   - **The controls still fail.** A real mapping with no commit is refused, and so are JSON `{"ok": true}` and elided `{'type': …}`, which `_mapping_literals` cannot parse (Run 1, Run 5).
2. **The smallest change masks placeholders. It does not skip unparsed cells.**
   - **Why not the brief's predicate.** "No mapping parses" would release 62 committed cells, and 38 of them are real readings (Run 12; the list is in `test.log`'s corpus classification). Examples are the `v11-v12-kept-backlog` JSON readings and `merged-review-v5` `{'short_code_field': 0, ...}`. The identifier-led pattern releases 24 cells, and every one of them is a placeholder or a brace expansion (predicate comparison in `test.log`). The pattern deliberately keeps `{}`, `{0,300}`, `${{ github.ref }}` and every quoted or colon-bearing span.
   - **What stays intact.** The "opens and never closes" check is a separate function and is unchanged. `CardResultCellTerminationTests` and its binding sweep pass (Run 6). The key-set check still runs on every cell that has a real brace pair. `_mapping_literals` still reads the unmasked cell, so a placeholder inside a quoted value, as in `{'p': '{root}/x'}`, cannot hide the mapping. The key-set, reordered, omitted and partial-dict tests in `CardResultReadingTests` pass (Run 6).
   - **The test is adds-only, in `_3`.** It reaches the first module through `from tests import test_report_content_contract as shard_1` and reads `shard_1.<name>` at call time. A name import fails: the first module imports `_2`, `_2` imports `_3`, and the first module defines these names only after line 7541. A name import from `_3` raised `ImportError … partially initialized module` the first time Run 5 imported the first module. The call-time form passes in both import orders (Run 4c).
   - **The end-to-end check.** With the fix in `e2e`'s working tree and the draft staged, both refusing sweeps pass over the whole corpus (Run 7c: 5 s and 119 s). Without the fix, the same two invocations fail with the IMPL-4 text (Run 7d).
   - **One harness artifact.** Run 7b committed the fix as a scratch commit, so HEAD moved off the draft's admitted head. The two sweeps then passed, but two unrelated admission checks failed for the moved HEAD ("a staged report must name its clean HEAD"). That measures the harness, not the fix.
   - **Lint and types.** Ruff is clean. Single-file `mypy` gives 110 errors in 7 files both before and with the fix, the same set, with none in shard 3 (Run 8).
3. **Preflight passing is the accepted split, not a second finding.**
   - **What preflight checks.** `round_close.py preflight` calls `report_preflight.draft_errors`, whose own docstring says it checks "editable bytes; this is never an admission or semantic verdict". It imports none of the `tests/` readers: `grep -c "card_result_reading_errors\|test_report_content_contract" tools/report_preflight.py` gives 0 (Run 2). On the unedited draft at `bde1d571` it reads `"errors":[]`, `"mechanically_valid":true` (Run 2).
   - **Where the content readers run.** The `CLAUDE.md` contract routes content readers through the staged-role dispatcher ("Stage the report by exact path, then run").
   - **Already decided.** v76 measured this same split (R3) and dropped "run the staged report readers … inside the verifier's draft preflight" as new gate surface on a protected route. Re-proposing it would be an addition. Once the false positive is gone, the split costs nothing here.
4. **Four raw-brace gates exist, and only this one needs the change.** `git grep -n 'find("{")\|rfind("}")'` over `tests/`, `tools/` and `references/` finds 4 gates:
   - **`card_result_cell_termination_errors`.** A closed placeholder never triggers it. All 22 committed open-only cells are real readings cut mid-token, the F-88 shape (Run 3).
   - **`card_result_cell_truncation_errors`.** It fires on a placeholder cell only when that cell also ends in two spaces. That residue is a truncation signal on its own, and nothing measured shows a false positive (Run 3).
   - **`tools/round_close.py` `render_report`.** It refuses a `{root}` implementation-report cell with "evidence quotes a mapping literal but names no commit" (Run 3). This is the same false positive, on the writer side. See Priced and kept.

## Open operator questions

1. **Inline, or a card?** CR-01 fits the bound (Run 10). It is not yet a subject of the inline route, which needs G-64 admission into 16.12.28 through `/add-to-cycle`, and it must land outside a protected verifier's start-to-commit window. Without that admission it is one card in the next guide. This report does not pick.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `card_result_reading_errors` itself, dating a copied reading | about 85 lines from `def` to `return errors` | a recorded measured failure: a reading copied from an earlier worktree, false at the declared Result commit | `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-06` (`F-79`); CR-01 releases only the 24 placeholder cells |
| `render_report`'s raw-brace commit check in `tools/round_close.py` | 46 lines across its three brace checks (`awk 'NR>=682 && NR<=727' tools/round_close.py`). It refuses `{root}` (Run 3). | no consumer refusal is on record, and a writer that is stricter than the reader fails closed. Aligning it would put a second source file into the change, outside the inline bound. v76 Q2 proposed "no" for the same alignment. | v76 `## Open operator questions` Q2; Run 3 |
| `card_result_cell_truncation_errors`' brace scope | 1 gate line | the two-space residue it reads is a real truncation signal, and no placeholder false positive is measured | `c4d38eb2`; Run 3 |
| preflight not running the content readers | 0 lines | the mechanical/semantic split is deliberate and was re-decided in v76 R3 | `tools/report_preflight.py` `draft_errors` docstring; v76 R3 |

## Additive recommendations found and dropped

- **Running the staged readers inside verifier preflight.** Dropped. It is new gate surface, and v76 already dropped it.
- **A docstring sentence naming the placeholder mask.** Dropped. The constant's name states it, and the sentence would push the change outside the inline bound.
- **Masking `${{ … }}` and CSS or JS `{ key: value }` fragments too.** Dropped. They occur only in pre-rule reports that no sweep reads, and widening the mask risks releasing real readings.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `6a91e8fdfdd436831a802372e01b9ac086777f17`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v109.md`
