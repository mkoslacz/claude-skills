# Operator decisions — review-cycle guardian mode: the specification's open decisions

**Generated:** 2026-11-25 23:26:24
**Source:** Mateusz's answer in this session's chat on 2026-11-25 to a /guide-me walkthrough over the draft specification `docs/specs/guardian-mode-20261125-2247.md` (SHA-256 9481d5538826291a1b2f324aaaedf4c01b8e79cae5aded774084ecf53965dbb9, kept off-tree until promotion), quoted verbatim: "D1-A / D2-A / D3-A / D4-A / D5 nie no ale jakoś się messagują przecież agenty w codexie / D6-A / D7-B / D8-A / D9-A", followed by "pracuj w trybie ciaglym, ide spac"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `98f0b7449ba987d71e78a08d1e6a743e8c3c7c5e`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-286 | D1: where guardian mode can be switched off | per invocation only, by explicit wording (D1-A) | the opt-out | Mateusz ("D1-A", 2026-11-25) | approved |
| G-287 | D2: may the guardian release without asking in the owner case | yes, patch versions only, in G-162's shape, reported over Remote Control; a minor or major version needs a fresh operator answer (D2-A) | guardian releases of patch versions | Mateusz ("D2-A", 2026-11-25) | approved |
| G-288 | D3: which rule decides the owner case | `gh api user --jq .login` equals the owner of the canonical repository `mkoslacz/claude-skills`, re-read before each outward act; an unknown login blocks every outward act (D3-A) | the owner rule | Mateusz ("D3-A", 2026-11-25) | approved |
| G-289 | D4: the guardian's model and effort when the cycle's own cannot be copied | the existing off-scale rule: record verbatim, strongest available effort with the degradation stated, ask only when unobservable (D4-A) | that rule | Mateusz ("D4-A", 2026-11-25) | approved |
| G-290 | D5: a Codex-orchestrated cycle | Mateusz rejected "off by default" ("nie no ale jakoś się messagują przecież agenty w codexie"). The coordinator resolves it as a Codex guardian reached over `codex queue --thread <session> --message <text>` (measured present in codex-cli 0.159.2, with `codex agents` and `codex remote-control`), the channel's delivery to be measured in acceptance; for Mateusz's review | Codex guardian over `codex queue` | coordinator on Mateusz's objection; for Mateusz's review | approved |
| G-291 | D6: an existing guardian with a different model, effort or mode | one guardian per toolkit folder; attach and print both configurations (D6-A) | that rule | Mateusz ("D6-A", 2026-11-25) | approved |
| G-292 | D7: another session also releases the toolkit | ordinary Git (newest origin tag, fast-forward push, retry on rejection) plus an owner session the operator names, to which the guardian hands findings while it lives (D7-B) | that rule | Mateusz ("D7-B", 2026-11-25) | approved |
| G-293 | D8: how wide "the same permissions" is | the permission mode only (D8-A) | that rule | Mateusz ("D8-A", 2026-11-25) | approved |
| G-294 | D9: the proposed expansions | accept P1 (no guardian for a toolkit-target cycle), P2 (status reply), P3 (tell reporters after a release), P4 (batch into one release) and P8 (every peer message through a scoped pragmatic review); drop P5 and P6; defer P7 (D9-A) | those expansions | Mateusz ("D9-A", 2026-11-25) | approved |

## Handoff
- Source: `none`
- Scope: `none`
- State: `reviewed`
- Evidence: `98f0b7449ba987d71e78a08d1e6a743e8c3c7c5e`
- Next: `none`
