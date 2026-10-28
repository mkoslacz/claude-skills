# Pragmatic Review — v28

## Review moment
- **Date:** 2026-10-27 21:10:56
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 6908aa85b5983125b4b1b04a6eef1dc0ad6c02ee — test: render the round-16 synthetic brief with its measurement supplement [integration]
- **Scope:** the implementation-report signer (`tools/implementation_authorship.py`, `tools/report_kit.py`, `references/implementation-report-authorship.md`, the `report signer effort` note in `references/runtime-execution.md`), judged under G-48 at Mateusz's request. Options weighed: (1) remove the signer, (2) run it at standard/default, (3) keep it, or a narrower cut. The protected verifier is out of scope.
- **Evidence:** readings, outputs and scripts are under `R28` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v28/`, and `R28/SHA256SUMS` pins every file. `R28/RESULT.md` holds the price, justification and breakage of each option.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.8.3

## Summary

A multi-card implementation report costs two Claude launches. In c19 the Sonnet-medium drafter ran 1,241 s and an estimated ~$5.40; the Opus-high signer then ran 718 s and ~$10.39. The signer re-reads almost exactly the drafter's input: 19.62 M cache-read tokens against the drafter's 19.34 M.

Across the 9 signer passes on this host, the signer changed one outcome word. That was c19's `IMPL-9`, and the drafter had already measured the miss and written it down; it deferred the decision only because its brief calls outcomes "proposals for the signer". Every other signer change was transcription.

Closure already belongs to the protected verifier. It downgraded 44 of the 255 cards Opus signers called `implemented`, and it verified none of the 13 cards they withheld.

The largest honest subtraction is to make the existing single-author class total (`CR-01`): one standard/default author drafts, decides and signs every report.
- Option 1, publishing the drafter's draft unsigned, needs a new admission path, so it adds rather than removes.
- Option 2 keeps the second launch and saves only part of its price.
- Option 3, keeping the signer as is, pays about 12 min and about $10 per multi-card round for transcription the verifier re-measures anyway.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 3 | ⚠️ med. | `tools/implementation_authorship.py` `single_author_class` and `SINGLE_AUTHOR_CARDS` (with `_signer_arm`'s `report signer effort` note); `tools/report_kit.py` `generate` (the drafter role); `references/implementation-report-authorship.md` `### Draft and sign` | **A second report launch per multi-card round.** c19: signer 718 s, ~$10.39 estimated (Opus $4/$20 from the table; the cache rates are an assumption). c18: 713 s across two signer launches (`R28/out/08-*`, `R28/out/13-*`). The signer re-reads almost exactly the drafter's input (19.62 M against 19.34 M cache-read tokens). **What it caught:** 1 outcome change in 9 passes (`R28/out/05-*`). That one was `IMPL-9`, whose drafter Evidence cell already reads "MISSED the production effect" with the same refusal (`R28/out/04-*`). The other changes are transcription (4 to 17 leaves per pass). The signer did not stop c18's staged-gate refusal, and it did not supply c19's required readings (`R28/out/02-*`). **Verifier against signer:** 211 verified, 44 `implemented` downgraded to `partial`, and 13 withheld cards none verified (`R28/out/07-*`). | **The report's second transcription pass**, nothing that admits or closes. A wrong outcome word can stand in the committed implementation report until the verifier records the real one; that is the measured status quo (44 downgrades). Four tests that pin the promoted signer for 3+ cards or a downgrade must be rewritten or deleted, including `test_a_downgraded_or_three_card_report_keeps_the_promoted_signer` (exit 0 today, `R28/out/11-*`). The protected verifier does not read the signer: the only readers of `implementation_authorship` are `round_close.py`, `report_preflight.py` and `report_kit.py`. Committed reports keep validating, because the drafter-record reader stays. | **Operator decisions, no measured failure.** `7030f0ed` came from follow-up 6 (`operator-findings-20261008-2231…` B-12..B-15, "`final` stays on the signer"). `operator-findings-20261013-0618…` B-05/OP-05 kept the Opus signer for multi-card and downgraded reports; for small reports it measured only "format and transcription defects the staged readers also catch". `operator-findings-20261014-0752…` OP-02 set the signer to Opus high, with A-02 "Unmeasured at emission". v23 kept the cap on "signers did real work", which `R28/out/01-*` and `R28/out/05-*` show was transcription. Searched: `git log -S` on `REPORT_DRAFTER_REQUIRED`, `REPORT_SIGNER_BELOW_FLOOR` and `SINGLE_AUTHOR`; `git grep -i` for drafter and signer across `docs/audits`, `docs/impl-guides` and `docs/diagnostics`; the vault `AI/`. | **Make the single-author class total.** `single_author_class` holds for every readable outcome map: delete `SINGLE_AUTHOR_CARDS` and the all-`implemented` clause. One standard/default author then drafts, decides and signs, through the existing signer-only route. `report_kit.generate` writes only that author's brief, script and route. Delete the `report signer effort` note and its reader, and the two-author procedure text. Keep the committed drafter-record reader, `REPORT_SIGNER_BELOW_FLOOR` at standard/default, preflight, `--required-readings`, the finding guard and the staged gate. Reverses B-05 and OP-02, so the decision is Mateusz's. Rejected: option 1, a drafter-only publication path that is new machinery; option 2, which keeps the second launch. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v28.md#CR-01` | Whether a report of any size or outcome admits one standard-tier author with no drafter | From the repository root: `python3 -m unittest tests.test_implementation_authorship.SingleAuthorReportTests.test_a_report_of_any_size_or_outcome_admits_one_standard_author`. The observable is the exit status. | Exit 1, the test is absent at `6908aa85` (`R28/out/10-absent-test.tests.test_implementation_authorship.SingleAuthorReportTests.test_a_report_of_any_size_or_outcome_admits_one_standard_author.txt`). Supplementary exact reading: `single_author_class` returns `False` for c19's 19-card map with `IMPL-9` failed (`R28/out/12-single-author-class-c19.txt`). |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The protected independent verifier | 9 runs over 8.9 h in the defect cycle (`operator-findings-20261013-0618…` E-02) | Out of scope by instruction, and pinned by recorded failures. It is also the real closure: 44 signer-`implemented` cards downgraded. | `R28/out/06-*`, `R28/out/07-*` |
| The reader of committed drafter records (`_validate_author` for `drafter`, `_drafter_arm` over the recorded contract, the contract identity) | Part of `tools/implementation_authorship.py`'s 850 lines | Committed signed reports embed drafter records, and those reports are immutable. Removing their reader would break their validation. | `R28/out/09-code-price.txt` |
| Option 1: publish the drafter's draft unsigned; the verifier decides | Would save the 718 s signer | Needs a new path past `REPORT_UNSIGNED_DRAFT` in `implementation_authorship.errors`, which the staged gate and `report_preflight` call. It also publishes outcomes from a role told to propose them. Once that role decides, it is the single author `CR-01` already provides. | `R28/RESULT.md` Option 1 |
| Option 2: signer at standard/default, drafter kept | Saves about half of ~$10.39 per round | A strict subset of `CR-01`'s saving. It keeps the second launch and every handoff refusal (`REPORT_DRAFTER_REQUIRED` in Litoralul, v25 CR-02). | `R28/RESULT.md` Option 2 |

## Additive recommendations found and dropped

- **The report brief should ask for the required readings.** c19's orchestrator appended them by hand after signing (`R28/out/02-*`), and the gap holds under every option. Fixing it adds a line to `report_kit._brief`, beside v25 CR-02, so it belongs to the code-review lens.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `6908aa85b5983125b4b1b04a6eef1dc0ad6c02ee`
- Next: `/add-to-cycle` for the running 16.9.0 Review Cycle (`docs/impl-guides/review-cycle-delivery-20261027-1057.md`), beside v23 (Q-01), v24, v25, v26 and v27. If `CR-01` is admitted, v25 `CR-02` (the signer brief keeps the drafter record) no longer applies to new reports.
