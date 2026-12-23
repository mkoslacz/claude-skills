# Operator decisions — v184 CR-01 and v182 CR-02 repaired by one direct commit and closed landed; v182 CR-01 and CR-03 stay open

**Generated:** 2026-12-23 10:55:21
**Source:** the operator's messages in the tmux session `sessions-review` on 2026-12-23, read by this session in that session's transcript. At 09:36 (`37d4f7e0`): "okej wobec tego skoordynuj to dzialanie tak, aby sesje plumbrule naprawily glowne problemy, zaczynajac od czekania, bo na tym najwiecej tracimy teraz w czasie". It answers a plan whose first point is this repair (an undeclared gate uses the existing classifier, an unknown command takes 2 of 6 slots) "Potem wydaj". At 09:41 (`4f6f0202`): "nie odkladaj pracy, przelacze konto, popraw i wyslij instrukcje aby jechac ciagiem, odpowiedz zgodnie z rekomendacjami", in answer to a status that puts the gate class into 16.13.10. The operator was not asked about the two rows below. They rest on that order and on G-162 (`docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md`).
**Target:** branch `claude/release-gate-class-20261223`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-472 | Route and closure for `docs/audits/pragmatic-review-report-v184.md#CR-01` and `docs/audits/pragmatic-review-report-v182.md#CR-02`, and who releases them | both are admitted into 16.13.10, repaired by the P1 route of `references/inline-repair.md` (`--commit-index --targeted-gate`, one commit outside the inline bound) and closed `landed`. `docs/audits/pragmatic-review-report-v182.md#CR-01` and `docs/audits/pragmatic-review-report-v182.md#CR-03` stay open: the code for CR-01 is not in this release. A separate release session publishes, because the author session waits for the operator's answer about CR-01 | the commit below, its two `landed` rows and the release | release session under the operator's order above and G-162; the coordinating session assigned the release | approved |

G-471 is left free: the author session planned it for v182 CR-01.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v184.md#CR-01` | landed | the operator's order of 2026-12-23 09:36 for this repair, quoted above; closed by the release session under G-162 (G-472) | landed (G-472): `gate-run` without a class takes the class of its own command, and medium for a command nobody recognises; the toolkit's runner still takes the whole host, also inside a shell string, and an explicit class still wins | a gate that needs the whole host runs beside another one because nobody named its class, or an unrecognised gate again waits for every slot | `8649de54bcef67c8e685ccc0157e8c9caa5b6bf2` | `python3 -m unittest tests.test_host_gate_lock.PoolTests.test_gate_run_without_a_class_shares_the_pool_unless_it_starts_the_runner` from the toolkit root; the observable is unittest's own result line, an exact structural reading | At `8649de54bcef67c8e685ccc0157e8c9caa5b6bf2^`: `FAILED (errors=1)` (the test is absent). At `8649de54bcef67c8e685ccc0157e8c9caa5b6bf2`: `OK`. The commit's targeted gate read `Ran 7645 tests in 839.7s across 197 modules (0 failed)` |
| `docs/audits/pragmatic-review-report-v182.md#CR-02` | landed | the release session under G-162 (G-472); the operator's order does not name this sentence | landed (G-472): the outcome skill says a finding closed by a `discharged` row is measured, as the closing check requires | the sentence goes, or the closing check stops requiring a discharged finding | `8649de54bcef67c8e685ccc0157e8c9caa5b6bf2` | `grep -c -F 'discharged' outcome-review/SKILL.md` — proxy: the word `discharged`; negative control: `references/review-lifecycle.md` as input → `6` | At `8649de54bcef67c8e685ccc0157e8c9caa5b6bf2^`: `0`. At `8649de54bcef67c8e685ccc0157e8c9caa5b6bf2`: `1`. The commit's targeted gate read `Ran 7645 tests in 839.7s across 197 modules (0 failed)` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v184.md`, `docs/audits/pragmatic-review-report-v182.md`
- Scope: `docs/audits/pragmatic-review-report-v184.md#CR-01`, `docs/audits/pragmatic-review-report-v182.md#CR-02`
- State: `reviewed`
- Evidence: `8649de54bcef67c8e685ccc0157e8c9caa5b6bf2`
- Next: `none`
