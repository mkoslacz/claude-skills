# Operator decisions — 16.12.28: v107 delivery, unattended guardian start, one verification-report exception

**Generated:** 2026-11-26 17:41:07
**Source:** Mateusz's answers in the coordinator session of 2026-11-26, quoted verbatim per row; the unattended-start source `docs/audits/operator-findings-20261126-1719-guardian-unattended.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `a08666592569c89ea737232c746149b61586b127`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-298 | How do the v107 findings (cr-v4-cycle `inner_redispatch` deadlock after the implement O(n) the amend refusal demands) ship, and what does the consumer do meanwhile? | "D1-A D2-A": the reviewed fix lands through P1 `--targeted-gate` in 16.12.28 after the guardian-mode closing outcome, with a landed row; cr-v4-cycle waits for 16.12.28 and then follows Route A | v107 CR-01 and CR-02 only | Mateusz | approved |
| G-299 | Must the guardian start without anyone attaching to tmux? | "D1-A": `install.sh` by default registers folder trust for `{root}` in Claude Code and Codex and installs the Codex rules the guardian commands need; the live acceptance must need zero dialogs | `docs/audits/operator-findings-20261126-1719-guardian-unattended.md` OP-01..OP-03 | Mateusz | approved |
| G-300 | Continue the attempt-2 acceptance by hand? | "D2-A": no; stop it and measure the Codex round trip in the next round, unattended | the next round's `## Live acceptance` | Mateusz | approved |
| G-301 | The staged card-reading readers refused `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-verify-report-20261126-1718.md` because its IMPL-4 Evidence cell holds the placeholder `{root}`, which they take for a mapping literal; how does the report enter? | "D1-A": the coordinator adds `read at \`bde1d571\`` to that one cell and commits it (8129598b); verdicts unchanged; the reader's false positive goes to the next pragmatic review | that one cell of that one report; one-time, like G-13 | Mateusz | approved |
| G-302 | Accept the prefix rules' leftover reach (trailing tokens: `tmux … ';' run-shell`, `--sandbox danger-full-access`, `gh api … -X DELETE`, any `codex queue --thread`; host-wide), or a validated wrapper? | "D2-C": one toolkit wrapper that validates its whole argv behind a single Codex rule, replacing `docs/audits/operator-findings-20261126-1719-guardian-unattended.md` OP-02's nine prefix rules; Mateusz removes the existing `has-session` entry from `~/.codex/rules/default.rules` himself | `docs/audits/operator-findings-20261126-1719-guardian-unattended.md` OP-02 as delivered; the default.rules line is operator-side | Mateusz | approved |
| G-303 | The source's remaining questions 3–5 | the unattended `/rename` naming route is a wrapper subcommand; scratch roots' trust entries stay after the acceptance; the routine never overwrites an explicit Codex `untrusted` (it reports it and writes nothing for that runtime) | those three rules | coordinator, recommended defaults shown to Mateusz with the G-302 question and not objected to; for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/operator-findings-20261126-1719-guardian-unattended.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `a08666592569c89ea737232c746149b61586b127`
- Next: `none`
