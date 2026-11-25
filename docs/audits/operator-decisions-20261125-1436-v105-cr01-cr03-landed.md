# Operator decisions — v105 CR-01..CR-03 admitted into 16.12.27, repaired inline and closed landed

**Generated:** 2026-11-25 14:36:36
**Source:** the standing operator instructions G-162 and G-175, applied by the coordinator on the Flutter NOP session's report sent at Mateusz's request (v105); for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `e6700298aca19959310a7e372222325ecbe8f151`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-280 | Route for `docs/audits/pragmatic-review-report-v105.md#CR-01` | admitted into 16.12.27, repaired inline (inside the bound: `extended-code-review/SKILL.md` +1/−0) and closed `landed` | the commit below and its `landed` row | coordinator under G-162 and G-175; for Mateusz's review | approved |
| G-281 | Route for `docs/audits/pragmatic-review-report-v105.md#CR-02` | admitted into 16.12.27, repaired inline (inside the bound: `references/review-areas.md` +3/−3, byte-neutral) and closed `landed` | the commit below and its `landed` row | coordinator under G-162 and G-175; for Mateusz's review | approved |
| G-282 | Route for `docs/audits/pragmatic-review-report-v105.md#CR-03` | admitted into 16.12.27, repaired inline (inside the bound: `references/convention-fit.md` +3/−1) and closed `landed` | the commit below and its `landed` row | coordinator under G-162 and G-175; for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v105.md#CR-01` | landed | coordinator under G-162 (G-280) | landed (G-280): extended-code-review audits the receiving head, or records `git diff --shortstat` from the audited commit as **Unreviewed range** | a code review again audits a tree other than the head it is committed to without saying so | `e516441cc96fb5573c42d7bc02f7db1a4eea4971` | From the repository root run `python3 -c 't=open("extended-code-review/SKILL.md").read();print("**Unreviewed range**" in t)'` — proxy: substring presence of the bold label; negative control: the same reading over `redo-code-review/SKILL.md` → `False` | At `e516441cc96fb5573c42d7bc02f7db1a4eea4971^`: `False`. At `e516441cc96fb5573c42d7bc02f7db1a4eea4971`: `True` |
| `docs/audits/pragmatic-review-report-v105.md#CR-02` | landed | coordinator under G-162 (G-281) | landed (G-281): area 16 sweeps `wc -l` over every source and puts every source over 1,000 LOC in one finding | a review again measures sources over 1,000 LOC and raises no finding | `fb2db5c0f2ac97157a3791aa111c8938576f2902` | From the repository root run `python3 -c 't=open("references/review-areas.md").read();s=t[t.index("### 16. "):t.index("### 17. ")];print("wc -l" in s and "in one finding" in s)'` — proxy: two substrings inside the area-16 section; negative control: the same reading over the area-15 section (`### 15. ` to `### 16. `) → `False` | At `fb2db5c0f2ac97157a3791aa111c8938576f2902^`: `False`. At `fb2db5c0f2ac97157a3791aa111c8938576f2902`: `True` |
| `docs/audits/pragmatic-review-report-v105.md#CR-03` | landed | coordinator under G-162 (G-282) | landed (G-282): convention fit also checks every inline literal whose value a token or constant holds | a review or verification again passes an inline literal a token holds | `e6700298aca19959310a7e372222325ecbe8f151` | From the repository root run `python3 -c 't=open("references/convention-fit.md").read();s=t[t.index("## Checks"):t.index("## Recording")];print("inline literal" in s)'` — proxy: substring inside the Checks section; negative control: the same reading over the `## Recording` section → `False` | At `e6700298aca19959310a7e372222325ecbe8f151^`: `False`. At `e6700298aca19959310a7e372222325ecbe8f151`: `True` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v105.md`
- Scope: `docs/audits/pragmatic-review-report-v105.md#CR-01`, `docs/audits/pragmatic-review-report-v105.md#CR-02`, `docs/audits/pragmatic-review-report-v105.md#CR-03`
- State: `reviewed`
- Evidence: `e516441cc96fb5573c42d7bc02f7db1a4eea4971`, `fb2db5c0f2ac97157a3791aa111c8938576f2902`, `e6700298aca19959310a7e372222325ecbe8f151`
- Next: `none`
