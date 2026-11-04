# Operator decisions — v63 routed to 16.12.5, and 16.12.4 IV-01 closed landed

**Generated:** 2026-11-05 00:31:46
**Source:** Mateusz's answer to the `/guide-me` walkthrough in this session's Claude Code chat, 2026-11-04 19:31, verbatim: "D1-A\nD2-A\nD3-A"; the standing instructions G-162, G-175 and G-64; the inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `7881791a56fa63a979c8972f6f0a8c2bb5ca52f4`

## Context

`docs/audits/pragmatic-review-report-v63.md` (CR-01, ⚠️ med.) makes `resume` read the declared `**Stall window:**` package field instead of only `GLOBAL_STALL_WINDOW = 2`. It arrived while wave `c23-16124-w1` was between its prepare and its close, so it could not join 16.12.4. The walkthrough asked three questions: when v63 ships, the floor of the amended window, and whether the consumer (NOP Figma parity) discharges its OP-01 instead of waiting. The 16.12.4 verification `docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215-verify-report-20261105-0005.md` verified all 17 cards and emitted IV-01 (💡 low, documentation), which the inline-repair route closes below.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-191 | When does v63 CR-01 ship | D1-A: as 16.12.5, its own small package right after 16.12.4; 16.12.4 unchanged | One 16.12.5 guide rooted in v63 (plus any pragmatic-review findings admitted before it is committed, under G-175), delivered, verified and released under G-162 | Mateusz (chat 2026-11-04 19:31, "D1-A") | approved |
| G-192 | Floor of an amended Stall window | D2-A: at least 2, as v63's prototype | `resume` refuses a `**Stall window:**` value that is not an integer of at least 2 | Mateusz (chat 2026-11-04 19:31, "D2-A") | approved |
| G-193 | Does the consumer discharge its OP-01 | D3-A: no; it waits for IMPL-01's verification on the v63 route | Relayed to the consumer session; no decision row in this repository | Mateusz (chat 2026-11-04 19:31, "D3-A") | approved |
| G-194 | Route for 16.12.4 verify-report `IV-01` | repaired inline and closed `landed` | The fix commit below and its `landed` row; released with 16.12.4 after the full gate | Mateusz (standing instructions G-162 and G-175; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215-verify-report-20261105-0005.md#IV-01` | landed | Mateusz (standing instructions G-162 and G-175; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | landed (G-194): the delivery-overhead-cuts bullet of `CLAUDE.md` now reads "A `--final` wave whose file-owning writers committed nothing ends `wave N: blocked — no writer commit` (exit 3)", one sentence naming a `--final` wave; no other byte changed | the garbled clause reappears in `CLAUDE.md` | `7881791a56fa63a979c8972f6f0a8c2bb5ca52f4` | `python3 -c "import sys;t=' '.join(open(sys.argv[1]).read().split());print(t.count('A wave whose '+chr(96)+'--final'+chr(96)+' wave whose'))" CLAUDE.md` — from the repository root; proxy: a substring count of `A wave whose`, a backticked `--final` and `wave whose` over `CLAUDE.md` with whitespace collapsed; negative control: `start-impl/SKILL.md` → `0` | `1` at `7881791a56fa63a979c8972f6f0a8c2bb5ca52f4^`; `0` at `7881791a56fa63a979c8972f6f0a8c2bb5ca52f4`; negative control `0` (2026-11-05) |

## Handoff
- Source: `docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215-verify-report-20261105-0005.md`
- Scope: `docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215-verify-report-20261105-0005.md#IV-01`
- State: `reviewed`
- Evidence: `7881791a56fa63a979c8972f6f0a8c2bb5ca52f4`
- Next: the 16.12.4 release; a closing outcome re-reads the row; then the 16.12.5 guide over `docs/audits/pragmatic-review-report-v63.md`
