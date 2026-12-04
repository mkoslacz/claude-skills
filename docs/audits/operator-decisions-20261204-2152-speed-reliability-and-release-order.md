# Operator decisions — toolkit speed, reliability and release order (assessments Q1–Q6)
**Generated:** 2026-12-04 21:52:32
**Source:** the coordinator's assessments `.plumbrule/tmp.noindex/evidence/c30-next-20261116/assess/q1-q2-scratchpad-and-compaction.md`, `q3-recurring-classes.md`, `q4-q5-skills-and-speed.md` and `q6-rework-duplication-waves.md` (evidence only, outside the lifecycle graph), answered by Mateusz on 2026-12-04 with displayed `/guide-me` codes.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, at `c0dade4d`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-449-D1 | Codex `service_tier` for gpt-6-luna | D1-A: `service_tier = "fast"` in `~/.codex/config.toml` now (sent as `priority`; A/B gpt-6-luna high: 1.41x tok/s, 1.30x wall); removed when the toolkit owns the default | operator machine config until the release that ships the default | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D2 | release split | D2-B: the szallas fix ships alone as 16.12.69; the fast default ships later | 16.12.69 scope | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D3 | per-cycle scratchpad | D3-C: one overwritten scratchpad per cycle outside the repository, capped at 6,144 B, seven fixed sections, never authority; `progress` reads the in-flight wave; a commit fence lets the decisions section point to an on-disk decisions file | a toolkit change through an ordinary source | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D4 | idle-point compaction | D4-A: background-launch tools print a compaction point; the rule lives in `references/continuous-mode.md`; a Claude Code `PostCompact` hook prints the scratchpad; heartbeat `*/30`; trigger at a hook-measured context of 150k tokens, calibrated from recorded compactions | a toolkit change plus a user-settings hook | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D5 | recurring defect classes | D5-A: all classes C1..C7 of the census plus the class-history check (every class census must fail on its pre-fix bytes); `/toolkit-repair` steps 1 and 3 and `references/finding-class.md` extended | the 16.12.70 package | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D6 | G-428-Q13 | D6-B: reopen narrowly: delivery-skill prose may be removed only where a fail-closed reader covers it, proven by a coverage census; new rules arrive as code with minimal skill text | delivery skills, under that census | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D7 | review-family checklists | D7-A: the brief builder injects the needed checklist slice instead of a pointer, at the family's next growth | review skills | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D8 | writer scratch | D8-A: writer scratch provisioned inside the worktree under an ignored path | writer sandbox | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D9 | plan admission timing | D9-A: every close dry-runs `plan_admission` for all remaining waves | `close` | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D10 | per-wave tests | D10-B (supersedes D10-A): each wave close runs the wave diff's test-reach set and that wave's card readings; the full gate runs only after waves the plan marks cross-module and at `--final` | wave close | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D11 | tool and test output | D11-A: bounded output by default, full log on disk | writer checks and gate wrappers | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D12 | planning effort | D12-A: planning stays at `max` (G-135 unchanged) | none | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D13 | card size | D13-C: runtime choice unchanged; the planner splits a long card whose files and DoD separate | `impl-guide` Step 4, reader-backed | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D14 | context re-record | D14-A: the final close re-records context figures before its full gate | final close | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D15 | release gate | D15-B: the release gate always runs fresh | release | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D16 | Luna effort | D16-B: Luna stays at `max` | none | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D17 | signer | D17-A: report-kit computes every mechanical fact; the signer judges card outcomes, deviations and warnings and drafts during the final gate | report step | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D18 | foreign tests | D18-A: a writer whose change alters refusal or message text runs every module its scope census names, whole and in both layouts | writer scope | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D19 | effect readings at `--final` | D19-A: a non-empty effect reading is an early warning; the coordinator records admit-into-the-next-repair-round or a knowing deferral before the report | final close and coordinator | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D20 | low test-only IVs | D20-B: the target-IV replan stays | none | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D21 | integration repair | D21-A: `--module` reruns after discovery, one reusable confirmatory `gate-run` | integration repair | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D22 | wave-close checks | D22-A: the wave close also runs both layouts of its reach set and ruff/mypy | wave close | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D23 | dependency scheduling | D23-B: wave barriers stay | none | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D24 | close order | D24-A: collect, readiness and delegated-row admissibility run before `full-gate` | close | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D25 | FAILED card | D25-A: one in-round redispatch by default; a scope widening is recorded as a decision | start-impl | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D26 | DoD readings | D26-A: every DoD bullet carries a reading or an explicit `judgment` mark, reader-enforced | guide cards | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D27 | release order | D27-B: 16.12.70 recurring classes (D5, D10, D18, D22, D26 and the new-layout and flaky-test identities); 16.12.71 fast default with opt-out plus D8, D9, D14, D24, D25; 16.12.72 D17, D19, D21, D11, D13; 16.12.73 D3, D4, D6, D7 | release plan | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |
| G-449-D28 | 16.12.69 timing | D28-A: release 16.12.69 after the verified round 1 and the szallas replay; the IV-01 round and the closing outcomes continue (both done: `cycle_complete` at `c0dade4d`) | 16.12.69 | Mateusz, in session `claude-code:04987605-2793-42c9-8947-388e1b544925`, by displayed code | approved |

Coordinator defaults G-445, G-446, G-447 and G-448 remain recorded for Mateusz's review in their own registers.

## Handoff
- Source: this register
- Scope: none
- State: `reviewed`
- Evidence: `c0dade4d`
- Next: `none`
