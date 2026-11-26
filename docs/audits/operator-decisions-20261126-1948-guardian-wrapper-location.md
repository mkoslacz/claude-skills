# Operator decisions — the guardian wrapper runs from an installed copy outside every Codex workspace

**Generated:** 2026-11-26 19:48:01
**Source:** Mateusz's answer in the coordinator session of 2026-11-26 to a /guide-me walkthrough on the planning owner's question about the unattended-start package of `docs/audits/operator-findings-20261126-1719-guardian-unattended.md`, quoted verbatim per row
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `be082a1f5eb9a19c5cf86a7f4a4a0ca69e6eaa1d`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-306 | The single Codex rule of G-302 names the wrapper by path; a Codex session with `workspace-write` in `{root}` (the Codex guardian included) could rewrite `{root}/tools/guardian_host.py` and then run it outside its sandbox. Keep the in-tree path or install a copy outside every Codex workspace? | "D1-A": `install.sh` copies `tools/guardian_host.py` and the `tools/codex` launcher it spawns into `${XDG_DATA_HOME:-~/.local/share}/plumbrule/bin/` with mode 0555, refreshing them on every install; the Codex rule and `references/guardian-mode.md` name that installed copy, never a path under `{root}` | `docs/audits/operator-findings-20261126-1719-guardian-unattended.md` OP-02 as delivered, on top of G-302 | Mateusz | approved |
| G-307 | May the recorded Codex guardian queue to any Codex thread on the daemon? | yes: the recorded guardian may answer any sender's thread, or it could not answer the cycle; every other sender may queue only to the recorded guardian's thread (recommended default) | that rule | coordinator, recommended default shown to Mateusz with the G-306 question and not objected to; for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/operator-findings-20261126-1719-guardian-unattended.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `be082a1f5eb9a19c5cf86a7f4a4a0ca69e6eaa1d`
- Next: `none`
