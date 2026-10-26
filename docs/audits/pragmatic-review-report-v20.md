# Pragmatic Review — v20

## Review moment
- **Date:** 2026-10-26 09:17:22
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 1b9853f6a03978df7b5579f92342bbf907431df1 — release: 16.8.1 — protected readers read a canonical tuple through docs/plumbrule
- **Scope:** one defect the asystent-2 consumer session reported on 16.8.1. It is re-deriving the evidence of its I0a implementation report (`ce92ca08`), whose launch inputs were deleted together with the delivery-evidence root on 2026-10-23. The required-readings step, `wave_driver.final_readings`, which close-round `--final` runs, refuses `IMPL-156: selected card has no command or manual reading`. The subject is the reading-lead grammar of `guide_readings`. It is judged under G-48: simplify or remove by default, and add a narrow guard only where that is the cheapest reliable fix. Readings, outputs and the diff are under `R20` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v20/`, and `R20/SHA256SUMS` pins every file. The consumer repository was only read. Every command ran in this session's own `git clone --shared` of it at `3f64ad968f643d70c17ae389697b6ff8fc6dc338`.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.8.1

## Summary

`READING_LEAD` accepts three committed reading leads: `` `ref` — From the … root …: ``, a bare `Read how:`, and the SPA `- **Read how (verbatim):**` bullet. 16.6.0 (`466b7e9c`, IMPL-6) added the last two because consumers had committed them. asystent-2's guides, I0a (`…-real-i0a-transition-impl-guide-20261020-0825.md`) and I0b-1, commit a fourth lead with no colon: `` `ref` — From the checkout root run `cmd`; control: … ``. A committed guide is immutable, so the lead cannot be reworded. On 16.8.1, `guide_readings` returns `[]` for the I0a guide, so `final_readings` refuses and I0a cannot get the `--required-readings` input `launch-verify` requires. `CR-01` widens the existing alternation by exactly that lead, ` run` followed by a backticked command. Nothing else changes.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 1 | ❌ crit. | `tools/wave_driver.py` `READING_LEAD`: the `From the [^`:]*root[^`:]*:` arm requires a colon, which asystent-2's committed guides do not write | **Measured, real tools, on the consumer's own inputs.** (1) On 16.8.1, `guide_readings` over the I0a guide at `c941ba50` returns `[]` (`R20/out/i0a-guide-readings-released.txt`), so `final_readings` refuses every card. It blocks the only route to I0a's protected verification: `--required-readings` is a required `launch-verify` argument, and the readiness check requires exactly these readings. Hand-writing them is forbidden. (2) The I0b-1 guide commits the same lead, so the same refusal awaits any re-derivation of it. | **Nothing.** Every line an existing arm reads is read identically, and only a reading block is read. The new arm needs ` run` followed by a backtick, so prose such as "from the checkout root runs nothing" stays unread (`IMPL-5` in the test). With the diff applied, `guide_readings` over the I0a guide returns exactly IMPL-156..IMPL-161 with their `read.py.txt` commands (`R20/out/i0a-guide-readings-fixed.txt`). `final_readings` for those six cards, run in a clone at `3f64ad96` after the consumer README's per-clone toolchain install, exits 0 on all six. `report_preflight.required_readings_errors` against the committed report at `ce92ca08` then returns `[]`, so every result matches the report literally (`R20/out/i0a-required-readings-fixed.json`). | **None for excluding the lead.** 16.6.0 IMPL-6's own rule was to read each grammar a consumer has committed. This lead was not among the committed guides read then: I0a's guide is from 2026-10-20, but no `final_readings` ran over it until now. | **Widen the one alternation:** `From the [^`:]*root(?:[^`:]*:\| run(?= `))` (`R20/cr01-reading-lead.diff`). `test_reading_grammar_accepts_all_three_leads_inside_reading_blocks` gains the asystent lead (`IMPL-4`, read) and a negative control (`IMPL-5`, a "root runs" sentence with no command, not read). Weighed and rejected: (i) a CLI taking explicit `card=command` pairs, which is a second source of obligations beside the guide; (ii) letting `launch-verify` read the results embedded in the report, which would make the report its own oracle; (iii) a free-form lead such as any `From the … root` prefix, which would read prose. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v20.md#CR-01` | The exit status of the reading-grammar test, whose cases include the asystent-2 lead and its no-command negative control | From the repository root: `python3 -m unittest tests.test_wave_driver_routes.WaveDriverRouteTests.test_reading_grammar_accepts_all_three_leads_inside_reading_blocks`. The observable is unittest's own result line and exit status. It is an exact structural reading. The control is the same command with only `R20/cr01-reading-lead.diff`'s `tests/` half applied to `1b9853f6`, which must exit 1. | With only the `tests/` half applied to 16.8.1's reader: exit 1 (`R20/out/test-released-reader.txt`). After this finding: exit 0, `OK` (`R20/out/test-fixed.txt`) |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `final_readings` refusing a selected card with no reading | 0 B | It is what made this visible. A blocked card with an operator-only reading (I0a `IMPL-162`, `OP-07`) is left out by selecting cards, not by loosening the refusal | `tools/wave_driver.py` `final_readings` |

## Additive recommendations found and dropped

- A standalone `wave_driver.py readings` CLI for re-deriving required readings outside `close-round --final`. The function is callable as it is, and only one re-derivation has needed it.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `1b9853f6a03978df7b5579f92342bbf907431df1`
- Next: a direct commit of `R20/cr01-reading-lead.diff`, closed by a `landed` row whose reading is this report's `Read how` at the delivery commit, released as 16.8.2 for the asystent-2 I0a verification held on it
